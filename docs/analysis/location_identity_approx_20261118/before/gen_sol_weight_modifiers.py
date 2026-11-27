"""Generate budget-neutral goods weight declarations and preserve source effects."""
import argparse
import re
import sys
from pathlib import Path
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from gen_goods_demand_overrides import iter_toplevel
from gen_sol_mnt_compat import _parse_top_level_blocks
ROOT=Path(__file__).resolve().parents[1]
VANILLA=ROOT/'.eu5-base/reference_game_files/game'
TARGETS=('stable','sol_standalone','sol_pp_compatibility_submod','sol_mnt_compatibility_submod','sol_jtg_compatibility_submod')
PAT=re.compile(r'\bglobal_([a-z_]+)_pop_demand\s*=')

def transform(block):
    """Only change demand keys, preserving every other field byte for byte."""
    result=PAT.sub(lambda m:f'sol_{m[1]}_weight =',block)
    result=re.sub(r'\bglobal_pop_demand\s*=\s*[^\s#}]+','',result)
    # Industry-generated global demand must be disabled at its actual source.
    demand=re.search(r'(?m)^\s*pop_demand\s*=\s*([^#\r\n]+)',result)
    goods=re.search(r'\bgoods\s*=\s*\{([^}]+)\}',result)
    if demand and goods:
        value=demand[1].strip()
        result=result[:demand.start()]+re.sub(r'pop_demand\s*=\s*[^#\r\n]+','pop_demand = 0',demand[0])+result[demand.end():]
        result=result[:-1]+'\n\tcountry_modifier = {\n'+''.join(f'\t\tsol_{g}_weight = {value}\n' for g in re.sub(r'#[^\n]*','',goods[1]).split())+'\t}\n}'
    return result

def generate(target):
    goods=set()
    for source in (VANILLA/'in_game/common/goods').glob('*.txt'):
        goods.update(k for k,b in iter_toplevel(source.read_text(encoding='utf-8-sig')) if 'default_market_price' in b)
    roots=[VANILLA]
    # Resolve configured compatibility mirrors from each generator rather than guessed IDs.
    if target=='sol_pp_compatibility_submod':
        import gen_sol_pp_compat as compat
        roots.append(compat.PP_ROOT)
    elif target=='sol_mnt_compatibility_submod':
        import gen_sol_mnt_compat as compat
        roots.append(compat.MNT_ROOT)
    elif target=='sol_jtg_compatibility_submod':
        roots.append(ROOT/'.eu5-base/reference_mods/3785316314')
    objects=[]
    for root in roots:
        for common in ('in_game/common','main_menu/common'):
            for path in sorted((root/common).rglob('*.txt')):
                directory=path.relative_to(root/common).parts[0]
                if directory in ('modifier_type_definitions','modifier_icons'): continue
                for obj in _parse_top_level_blocks(path.read_text(encoding='utf-8-sig'),path):
                    objects.append(((common,directory,obj.key),path,obj))
    relevant={index for index,path,obj in objects if PAT.search(obj.body) or re.search(r'\bglobal_pop_demand\s*=',obj.body) or index[1]=='industry_types' and re.search(r'\bpop_demand\s*=',obj.body)}
    # Existing SOL authorities load before this final takeover; preserve their effective fields.
    local_targets=('stable',target) if target not in ('stable','sol_standalone') else (target,)
    for local_target in dict.fromkeys(local_targets):
        local_root=ROOT/'src'/local_target
        for common in ('in_game/common','main_menu/common'):
            for path in sorted((local_root/common).rglob('*.txt')):
                if path.name=='zzzz_SOL_weight_sources.txt': continue
                directory=path.relative_to(local_root/common).parts[0]
                for obj in _parse_top_level_blocks(path.read_text(encoding='utf-8-sig'),path):
                    index=(common,directory,obj.key)
                    if index in relevant: objects.append((index,path,obj))
    resolved={}
    for index,path,obj in objects:
        if index not in relevant: continue
        if obj.operation in ('INJECT','TRY_INJECT'):
            if index not in resolved:
                if obj.operation=='TRY_INJECT': continue
                raise ValueError(f'INJECT target missing {path}:{obj.key}')
            prior_path,prior=resolved[index]
            body=prior[prior.index('{')+1:-1]+'\n'+obj.body # INJECT appends direct fields; preserve duplicate child blocks exactly.
            resolved[index]=(path,obj.key+' = {'+body+'}')
        else: resolved[index]=(path,obj.key+' = {'+obj.body+'}')
    resolved={k:v for k,v in resolved.items() if PAT.search(v[1]) or re.search(r'\bglobal_pop_demand\s*=',v[1]) or k[1]=='industry_types' and re.search(r'\bpop_demand\s*=',v[1])}
    for (common,directory,key),(path,block) in resolved.items():
        goods.update(PAT.findall(block))
        if directory=='industry_types':
            match=re.search(r'\bgoods\s*=\s*\{([^}]+)\}',block)
            if match: goods.update(re.sub(r'#[^\n]*','',match[1]).split())
    from sol_diet_profiles import load_target_profiles
    diet=load_target_profiles(target)
    files={'in_game/common/'+k:v for k,v in diet.render_native_overrides().items()}; audit=[]
    files['in_game/common/script_values/SOL_diet_profile_values.txt']=diet.render_profile_value(cached=True)
    goods.update(g for values in diet.profiles.values() for g in values)
    if target=='sol_jtg_compatibility_submod':
        from sol_substitution_profile import load_jtg_profile
        goods.update(load_jtg_profile().goods)
    factor_lines=[]
    for good in sorted(goods):
        factor_lines += [f'sol_diet_factor_{good} = {{', 'value = 1']
        by_value={}
        for index,profile in diet.profiles.items():
            value=profile.get(good,1.)
            if value!=1: by_value.setdefault(value,[]).append(index)
        for value,ids in sorted(by_value.items()):
            terms=' '.join(f'local_var:sol_diet_profile_id = {index}' for index in ids)
            factor_lines.append(f'if = {{ limit = {{ OR = {{ {terms} }} }} value = {value:.5f} }}')
        factor_lines.append('}')
    files['in_game/common/script_values/SOL_diet_factor_values.txt']='\n'.join(factor_lines)+'\n' 
    for (common,directory,key),(path,block) in sorted(resolved.items()):
        rel=f'{common}/{directory}/zzzz_SOL_weight_sources.txt'
        files[rel]=files.get(rel,'# Generated by gen_sol_weight_modifiers.py; preserve all unrelated source fields.\n')+f'# Source: {path.as_posix()}\nREPLACE:'+transform(block)+'\n\n'
        audit.append({'source':str(path),'key':key,'goods':PAT.findall(block),'removed_global_population_demand':bool(re.search(r'\bglobal_pop_demand\s*=',block))})
    files['main_menu/common/modifier_type_definitions/SOL_goods_weight_types.txt']=''.join(f'sol_{g}_weight = {{ percent = yes game_data = {{ category = country }} }}\n' for g in sorted(goods))
    files['main_menu/common/modifier_icons/SOL_goods_weight_icons.txt']=''.join(f'sol_{g}_weight = {{ positive = "gfx/interface/icons/modifier_types/global_pop_demand.dds" }}\n' for g in sorted(goods))
    for lang in ('english','simp_chinese'):
        files[f'main_menu/localization/{lang}/SOL_goods_weight_l_{lang}.yml']=f'l_{lang}:\n'+''.join(f' MODIFIER_TYPE_NAME_sol_{g}_weight: "'+(f'${g}$ weight' if lang=='english' else f'${g}$的权重')+'"\n'+f' MODIFIER_TYPE_DESC_sol_{g}_weight: "'+('Redistributes the group budget toward this good.' if lang=='english' else '调整该商品在组内的预算分配权重。')+'"\n' for g in sorted(goods))
    return files,audit

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--target',choices=(*TARGETS,'all'),default='all');parser.add_argument('--check',action='store_true'); args=parser.parse_args()
    failed=False
    for target in TARGETS if args.target=='all' else (args.target,):
        files,audit=generate(target)
        for rel,content in files.items():
            path=ROOT/'src'/target/rel; data=b'\xef\xbb\xbf'+content.encode('utf-8')
            if args.check:
                if not path.exists() or path.read_bytes()!=data: print('[FAIL]',path);failed=True
            else: path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        print(f'{target}: {len(audit)} demand sources, {len(files)} files')
    raise SystemExit(failed)
if __name__=='__main__': main()
