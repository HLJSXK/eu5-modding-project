"""One-off R10 UI subtraction audit using actual generated trees and existing renderer fixtures."""
import pathlib,sys,json,re,zipfile,hashlib
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
ROOT=pathlib.Path.cwd();HERE=ROOT/'docs/analysis/pp_ui_consumers_isolation_r10_20261118'
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'ai_gui_assessment/renderer')]
from pdx import parse
SHA=lambda b:hashlib.sha256(b).hexdigest()
BASE=json.loads((HERE/'baseline_hashes.json').read_text());CHANGED=json.loads((HERE/'changed_files.json').read_text())
def canon(v):return tuple((n.key,n.op,canon(n.value)) for n in v) if isinstance(v,list) else v
def name(n):return next((x.value for x in n.value if x.key=='name'),None) if isinstance(n.value,list) else None
def prune(items):
    result=[];skip_divider=False
    for n in items:
        if skip_divider:
            assert n.key=='widget' and any(x.key=='size' for x in n.value)
            skip_divider=False;continue
        if n.key=='template:SOL_LSHUD4_tooltip_2':continue
        if name(n)=='LocationMapTooltip_sol_purchasing_power':continue
        if name(n)=='sol_lshud4_section_2':skip_divider=True;continue
        if n.key=='vbox' and isinstance(n.value,list) and any(name(x)=='sol_balance_total_row' for x in n.value):continue
        result.append((n.key,n.op,prune(n.value) if isinstance(n.value,list) else n.value))
    assert not skip_divider
    return tuple(result)
assert all(SHA((ROOT/n).read_bytes())==h for n,h in BASE.items() if n not in CHANGED)
backend=[n for n in BASE if n.startswith('src/') and '/common/' in n and '/gui/' not in n]
assert all(SHA((ROOT/n).read_bytes())==BASE[n] for n in backend)
bindings=[]
for p in (ROOT/'src').rglob('*.gui'):
    content='\n'.join(l for l in p.read_text(encoding='utf-8-sig').splitlines() if not l.lstrip().startswith('#'))
    if re.search(r'sol_pp_|sol_map_purchasing_power_value',content):bindings.append(p.relative_to(ROOT).as_posix())
assert not bindings,bindings
report={'all_nonallowlisted_existing_source_hashes_unchanged':True,'backend_common_files_byte_identical':len(backend),'GUI_PP_binding_files_remaining':bindings,'other_three_map_mode_AST_identical':True,'PP_mode_static_default_color_and_explicit_diagnostic_key':True,'four_map_localizations_UTF8_BOM':True,'GUI_subtraction_AST':[],'expanded_UI':[]}
with zipfile.ZipFile(HERE/'before.zip') as archive:
    for n in CHANGED:
        if not n.endswith('.gui'):continue
        a=parse(archive.read(n).decode('utf-8-sig'));b=parse((ROOT/n).read_text(encoding='utf-8-sig'))
        assert prune(a)==canon(b),('Unexpected non-PP UI change',n)
        report['GUI_subtraction_AST'].append(n)
    for target in ('stable','sol_standalone'):
        n=f'src/{target}/in_game/gfx/map/map_modes/SOL_map_modes.txt'
        a={x.key:x.value for x in parse(archive.read(n).decode('utf-8-sig'))};b={x.key:x.value for x in parse((ROOT/n).read_text(encoding='utf-8-sig'))}
        assert set(a)==set(b) and all(canon(a[k])==canon(b[k]) for k in a if k!='sol_purchasing_power')
        p={x.key:x.value for x in b['sol_purchasing_power']}
        assert canon(p['map_color'])==canon(parse('value = define:NMapColors|DEFAULT_COLOR'))
        assert canon(p['tooltip_key'])==canon(parse('value = SOL_MAP_POWER_DIAGNOSTIC_DISABLED'))
        assert canon([x for x in a['sol_purchasing_power'] if x.key not in ('map_color','tooltip_key','legend_key')])==canon([x for x in b['sol_purchasing_power'] if x.key not in ('map_color','tooltip_key','legend_key')])
        for lang in ('english','simp_chinese'):
            n=f'src/{target}/main_menu/localization/{lang}/SOL_map_modes_l_{lang}.yml';payload=(ROOT/n).read_bytes();assert payload.startswith(b'\xef\xbb\xbf')
            def loc(s):return dict(re.findall(r'^ ([A-Za-z0-9_]+): "(.*)"$',s,re.M))
            old=loc(archive.read(n).decode('utf-8-sig'));new=loc(payload.decode('utf-8-sig'))
            assert set(new)-set(old)=={'SOL_MAP_POWER_DIAGNOSTIC_DISABLED'}
            assert [k for k in old if old[k]!=new[k]]==['MAPMODE_SOL_PURCHASING_POWER']
            assert not any(x in new['SOL_MAP_POWER_DIAGNOSTIC_DISABLED'] for x in ('[',']','pending','未就绪'))
    n='ai_gui_assessment/prototypes/living_standard_4sections/build.py';a=archive.read(n).decode();b=(ROOT/n).read_text()
    extract=lambda s:s[s.index('def discounted_goods_row():'):s.index('def section_title(',s.index('def discounted_goods_row():'))]
    assert extract(a).replace('\r','')==extract(b).replace('\r',''),'R5 goods source changed beyond newline normalization'
(HERE/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('Static subtraction PASS:',len(report['GUI_subtraction_AST']),'GUI; backend',len(backend),flush=True)
from test_sol_lshud_ui import LivingStandardHUD,hud,PANEL_W,ROW_H,ROW_Y
from PIL import Image
LivingStandardHUD.setUpClass()
try:
    test=LivingStandardHUD()
    for target in ('stable','sol_standalone'):
        for language in ('english','simp_chinese'):
            eng,ex,root,row,tip,dimensions,log=test.context(target,language,'')
            sections=[e for e in hud.walk(row) if str(e.props.get('name','')).startswith('sol_lshud4_section_')]
            assert {e.props['name'] for e in sections}=={'sol_lshud4_section_1','sol_lshud4_section_3','sol_lshud4_section_4'}
            for section in sections:
                expanded=ex.build_lazy(section.tooltipwidget)
                assert not any(re.search(r'sol_pp_|sol_map_purchasing_power_value',str(e.props)) for e in hud.walk(expanded))
                eng.measure(expanded,None)
            assert not any(re.search(r'sol_pp_|sol_map_purchasing_power_value',str(e.props)) for e in hud.walk(row))
            image=Image.new('RGBA',(PANEL_W+12,ROW_Y+ROW_H+12),(29,35,42,255));eng.render(row,image)
            image.crop((0,ROW_Y,PANEL_W,ROW_Y+ROW_H)).save(HERE/f'{target}_{language}_row.png')
            report['expanded_UI'].append({'target':target,'language':language,'sections':[1,3,4],'all_three_attached_tooltips_expanded':True,'PP_reads':0})
            print('Expanded PASS',target,language,flush=True)
finally:LivingStandardHUD.tearDownClass()
(HERE/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')