"""Validate and publish the v2 remote-neighbor propagation correction."""
from pathlib import Path
from copy import deepcopy
import argparse,base64,gzip,hashlib,html,json,shutil,sys
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .p003_review import fit,source_summary,region_summary
from .remote_propagation_acceptance import run_checks,TESTS
ROOT=Path(__file__).resolve().parents[2]
GOODS=('coffee','tea','tobacco')
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def first(x):
    values=np.flatnonzero(x);return int(values[0]) if len(values) else None

def write_benchmarks(run,old,docs,staging):
    """Every release includes the complete inventory, never just aggregate scores."""
    result,prior=read(run/'result.json'),read(old/'result.json');manifest=read(run/'run_started.json');targets=read(ROOT/'tools/obsession_sim/regional_targets.json')['targets'];spec=read(ROOT/'tools/obsession_sim/acceptance_spec.json')
    by={r['id']:r for r in result['milestones']};old_by={r['id']:r for r in prior['milestones']}
    scopes={'coffee_0':'南也门area','coffee_1':'汉志area（麦加区域代理）','coffee_2':'埃及region（开罗区域代理）','coffee_3':'黎凡特area（叙利亚区域代理）','coffee_4':'巴尔干region（君堡区域代理）','coffee_5':'波斯region','coffee_6':'意大利region接触','coffee_7':'意大利region风尚（威尼斯区域代理）','coffee_8':'1337英属大不列颠地点','coffee_9':'荷兰+布拉班特+佛兰德斯area','coffee_10':'法国region','coffee_11':'奥地利area（维也纳区域代理）','coffee_12':'北德region','tea_1':'日本region','tea_2':'呼罗珊region（中亚代理）','tea_3':'俄国region接触','tea_4':'俄国region风尚','tea_5':'波斯region','tea_6':'低地三个area接触','tea_7':'低地三个area风尚','tea_8':'1337英属大不列颠地点接触','tea_9':'1337英属大不列颠地点风尚','tea_10':'1337英属大不列颠地点痴迷','tea_11':'北德+斯堪的纳维亚region','tobacco_0':'伊比利亚region','tobacco_1':'法国region','tobacco_2':'1337英属大不列颠地点','tobacco_3':'低地三个area','tobacco_4':'巴尔干region（奥斯曼区域代理）','tobacco_5':'日本region','tobacco_6':'华南region','tobacco_7':'印度斯坦region','tobacco_8':'俄国region','tobacco_9':'几内亚region（西非代理）','tobacco_10':'北德+南德region'}
    goods={'coffee':'咖啡','tea':'茶','tobacco':'烟草'}
    date=lambda t:'未达' if t is None else f'{1337+t//12}-{t%12+1:02d}'
    def status(row):return '未达' if row['simulated_month'] is None else '容差内' if row['within_tolerance'] else '仅2tol内' if row['within_2tol'] else '超2tol'
    def definition(t):return '同期≥50%人口地点x>0（接触代理）' if t['threshold']=='positive' else f"同期≥50%人口地点effective x≥{t['threshold']}"
    formal=[];other=[]
    for target in targets:
        item=dict(target,scope_zh=scopes[target['id']],good_zh=goods[target['good']],definition_zh=definition(target),tolerance_years=target['tolerance_months']/12)
        if target['split']=='holdout':item.update(category='holdout',status_zh='本轮未评分（前版也未评分）');assert target['id'] not in by
        elif not target.get('scored',True):item.update(category='excluded_input',status_zh='输入基准，未纳入验收')
        else:
            actual=by[target['id']];before=old_by[target['id']];month=actual['simulated_month'];old_month=before['simulated_month'];change='日期不变' if month==old_month else '新增未达' if month is None else '恢复到达' if old_month is None else ('晚' if month>old_month else '早')+f'{abs(month-old_month)}月'
            item.update(category='formal_fit' if target['grade'] in ('A','B') else 'auxiliary',actual_month=month,actual_date=date(month),error_months=actual['error_months'],error_years=actual['error_months']/12 if actual['error_months'] is not None else None,status_zh=status(actual),previous_date=date(old_month),previous_status_zh=status(before),change_zh=change)
        (formal if item['category']=='formal_fit' else other).append(item)
    assert len(targets)==35 and len(formal)==24 and len(other)==11
    totals=dict(targets=35,formal=24,reached=sum(v['actual_month'] is not None for v in formal),within_tol=sum(v['status_zh']=='容差内' for v in formal),within_2tol=sum(v['status_zh'] in ('容差内','仅2tol内') for v in formal),holdout=9,auxiliary=1,excluded_input=1)
    assert totals['within_tol']/24==result['fit_within_tol'] and totals['within_2tol']/24==result['fit_within_2tol']
    rules={'coffee_europe_before_1500':'1500年前，首都在欧洲的国家咖啡人口加权均值≥1','coffee_east_asia_before_1650':'1650年前，首都在东亚的国家咖啡人口加权均值≥20','tea_stage3_anatolia_region':'1800年前，安纳托利亚同期≥50%人口地点茶x≥45','tea_stage3_france_region':'法国同期≥50%人口地点茶x≥45','tea_stage3_italy_region':'意大利同期≥50%人口地点茶x≥45','european_tea_without_contact':'尚无可追溯欧洲接触输入时，欧洲已出现茶x>0','tobacco_outside_america_before_possession':'跨洋国家取得美洲烟草原料地之前，美洲外已出现烟草x>0','muslim_wine_and_coffee':'Muslim国家wine与coffee人口加权均值同时≥45；当前wine最高30，结构不可有效检验'}
    violations=dict(result['violations']);old_violations=dict(prior['violations']);assert set(violations)<=set(rules)
    negative=[dict(id=key,definition_zh=text,status_zh='违规' if key in violations else '无违规，但结构不可有效检验' if key=='muslim_wine_and_coffee' else '本轮未见违规',actual=violations.get(key),first_date=date(violations[key]['month']) if key in violations else None,previous_first_date=date(old_violations[key]['month']) if key in old_violations else None) for key,text in rules.items()]
    ktext={'K1':'人口前20%国家：首次商人常驻stage2咖啡市场→首都x20，50–180年','K2':'既有饮品国家均值≥20时100年内竞争饮品均值<45；原饮品跌破20则不判','K3':'高税/垄断撤销→国家stage3，0–40年；机制未设计，禁用','K4':'仅取得原料地且无非本地输入，不应在100年内到国家stage2','K5':'人口前20%国家：首个非本地烟草输入→国家均值x20，5–55年','K6':'stage2禁令后30年最低强度仍≥初值一半','K7':'源市场stage2后，固定3个同宗教共享商人市场中第2个stage2须20–80年'}
    definitions={v['id']:v for v in spec['K']};conditional=[]
    for row in result['K']:
        cases=row['cases'];counts={s:sum(v['status']==s for v in cases) for s in ('pass','fail','untriggered')};delays=[(v['t1']-v['t0'])/12 for v in cases if v['status'] in ('pass','fail') and v.get('t1') is not None];state='禁用/未实现' if not definitions[row['id']]['enabled'] else '失败' if row['status']=='fail' else '通过' if row['status']=='pass' else '未形成有效判定'
        conditional.append(dict(id=row['id'],definition_zh=ktext[row['id']],specification=definitions[row['id']],status_zh=state,case_counts=counts,total_cases=len(cases),observed_delay_years_min=min(delays) if delays else None,observed_delay_years_max=max(delays) if delays else None,observed_delay_count=len(delays),cases_source=f"result.json K.{row['id']}.cases"))
    old_k = {v['id']: v for v in prior['K']}
    for row in conditional:
        before = old_k[row['id']]
        row['previous_status'] = before['status']
        row['previous_case_counts'] = {state: sum(v['status']==state for v in before['cases']) for state in ('pass','fail','untriggered')}
    assert len(negative)==8 and len(conditional)==7
    inventory=dict(producer=dict(run=str(run.relative_to(ROOT)),comparison_run=str(old.relative_to(ROOT)),runtime_hash=manifest['runtime_hash'],result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),months=result['end_month'],fit_only=result['fit_only']),totals=totals,measurement='所有历史时点目标均要求同月当前人口权重至少50%的地点达到对应强度阈值；不是单城、累计曾达或人口采纳率。ENG选择器固定为1337年英属大不列颠地点。',formal=formal,other_targets=other,negative_constraints=negative,conditional_benchmarks=conditional,p_K=result['p_K'],triggered_K=result['triggered_K'])
    intro=f"本轮结果：{totals['reached']}/24到达，{totals['within_tol']}/24容差内，{totals['within_2tol']}/24累计两倍容差内。35时点目标+8负约束+7条件，共50条。";md=['# 当前发布结果：完整历史benchmark逐条成绩',intro,'实际run：`'+inventory['producer']['run']+'`；runtime：`'+manifest['runtime_hash']+'`。','对照run：`'+inventory['producer']['comparison_run']+'`。','口径：'+inventory['measurement'],'仅2tol内不含原容差内；累计2tol包含原容差内。未评分不等于未达。'];web=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>本轮完整benchmark成绩</title><style>body{font:14px system-ui,"Microsoft YaHei";margin:24px;color:#193e37}table{border-collapse:collapse;width:100%;margin:16px 0}th,td{border:1px solid #ccd6d0;padding:7px;text-align:left}th{background:#e9f0ec}code{word-break:break-all}</style><h1>本轮完整benchmark逐条成绩</h1><p><a href="./">返回动画</a> · <a href="benchmarks.json">机器JSON</a> · <a href="benchmarks.md">Markdown</a></p><p>'+html.escape(intro)+'</p><p>run：<code>'+html.escape(inventory['producer']['run'])+'</code></p><p>对照run：<code>'+html.escape(inventory['producer']['comparison_run'])+'</code></p><p>runtime：<code>'+manifest['runtime_hash']+'</code></p><p>所有时点目标均按同期实际人口权重≥50%地点满足阈值；不是单城市/累计ever或采纳率。ENG为1337英属大不列颠选择器。仅2tol内不含原容差内。</p>']
    def table(title,headers,rows):
        md.extend(['\n## '+title,'','|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|',*['|'+'|'.join(map(str,row))+'|' for row in rows]]);web.append('<h2>'+html.escape(title)+'</h2><table><thead><tr>'+''.join('<th>'+html.escape(str(v))+'</th>' for v in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>')
    def error(v):return '—' if v.get('error_years') is None else ('早' if v['error_years']<0 else '晚')+f"{abs(v['error_years']):.2f}年"
    table('24正式B级fit',('ID','商品/实际区域','定义','目标±年','本轮日期','偏差','判定','前版日期/状态与变化'),[[v['id'],v['good_zh']+'·'+v['scope_zh'],v['definition_zh'],f"{v['target_year']}±{v['tolerance_years']:g}",v['actual_date'],error(v),v['status_zh'],v['previous_date']+' / '+v['previous_status_zh']+'；'+v['change_zh']] for v in formal])
    table('其余11目标：辅助、输入与未评分holdout',('ID/等级','商品/实际区域','定义','目标±年','类别/本轮现状'),[[v['id']+'/'+v['grade'],v['good_zh']+'·'+v['scope_zh'],v['definition_zh'],f"{v['target_year']}±{v['tolerance_years']:g}",(v['actual_date']+'，'+error(v)+'，'+v['status_zh']+'；C级参考不进正式分母') if v['category']=='auxiliary' else v['status_zh']] for v in other])
    table('8负约束',('ID','具体条件','本轮现状','本轮首次违规','前版首次违规'),[[v['id'],v['definition_zh'],v['status_zh'],v['first_date'] or '—',v['previous_first_date'] or '—'] for v in negative])
    table('7条件benchmark',('ID','定义/目标','本轮状态','case实况','已达延迟年范围','前版状态/通过/失败/未判'),[[v['id'],v['definition_zh'],v['status_zh'],f"通过{v['case_counts']['pass']} / 失败{v['case_counts']['fail']} / 未判{v['case_counts']['untriggered']}",'—' if v['observed_delay_years_min'] is None else f"{v['observed_delay_years_min']:.3f}–{v['observed_delay_years_max']:.3f}", v['previous_status']+' / '+'/'.join(str(v['previous_case_counts'][k]) for k in ('pass','fail','untriggered'))] for v in conditional])
    note='各K项按本轮实际cases计算；禁用项不评分，未形成有效判定不是通过。p_K='+str(result['p_K'])+'，有判定类型'+str(result['triggered_K'])+'。本轮仅R/S/seed0，不等于完整多种子验收矩阵。';md.extend(['\n'+note,'\n源：regional_targets.json、measurement.py、acceptance.py、acceptance_spec.json、conditional.py及上述实际result。']);web.append('<p>'+html.escape(note)+'</p></html>')
    for folder in (docs,staging):
        write(folder/'benchmarks.json',inventory);(folder/'benchmarks.md').write_text('\n'.join(md)+'\n',encoding='utf-8');(folder/'benchmarks.html').write_text(''.join(web),encoding='utf-8')
    return inventory

def landing(folder,center,graph):
    inputs=read(folder/'inputs.json');events=[r for r in inputs if r['good']=='coffee' and r['node']==center and r['accepted'] and r['actual_delta']>0];begin=events[0]['month'] if events else None
    relays=read(folder/'relay_monthly.json');diag=read(folder/'diagnostic.json')['cities'];result=dict(center=center,name=graph[center],first_remote=events[0] if events else None,remote_events_total=len(events),remote_events_first360=sum(r['month']<begin+360 for r in events) if begin is not None else None,neighbors=[])
    if str(center) in relays:
        row=relays[str(center)];values=np.asarray(row['x']);j=row['nodes'].index(center);end=next((t for t in range(begin+1,len(values)) if values[t,j]<20),len(values)) if begin is not None else None;result['donor_first_hot_segment_end_exclusive']=end
        for i,v in enumerate(row['nodes']):
            if v==center:continue
            hot=first(values[:,i]>=20);result['neighbors'].append(dict(node=v,name=graph[v],precision='monthly',first_positive=first(values[:,i]>0),first6=first(values[:,i]>=6),first20=hot,peak_x=float(values[:,i].max()),direct_remote_before_hot=any(e['good']=='coffee' and e['node']==v and e['accepted'] and e['actual_delta']>0 and (hot is None or e['month']<=hot) for e in inputs)))
    else:
        row=diag['coffee_7'];assert center==18378 and len(row['neighbors'])==1;v=row['neighbors'][0];data=json.loads(gzip.decompress((folder/'annual_coffee.json.gz').read_bytes()));x=np.array([np.frombuffer(base64.b64decode(r['values_b64']),dtype='<u2')[v] for r in data['x_frames']],dtype=float)*(100/65535);months=[r['month'] for r in data['frames']];hot=row['first_all_hot'];result['neighbors'].append(dict(node=v,name=graph[v],precision='first20 exact from one-neighbor monthly city diagnostic; other values annual samples',first_positive_annual_sample=months[first(x>0)] if np.any(x>0) else None,first6_annual_sample=months[first(x>=6)] if np.any(x>=6) else None,first20=hot,annual_peak_x=float(x.max()),direct_remote_before_hot=any(e['good']=='coffee' and e['node']==v and e['accepted'] and e['actual_delta']>0 and (hot is None or e['month']<=hot) for e in inputs)))
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--publish',action='store_true');args=parser.parse_args()
    docs=ROOT/'docs/design/obsession/experiments/remote_neighbor_fix';protocol=read(docs/'protocol.json');run=ROOT/protocol['candidate_run'];old=ROOT/protocol['comparison_run'];replay=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay';oldpage=replay/'any_hot_v1'
    m=read(run/'run_started.json');done=read(run/'completed.json');r=read(run/'result.json');om=read(old/'run_started.json');prior=read(old/'result.json')
    assert done['manifest']==m and done['months']==r['end_month']==6000 and done['service_complete'] and r['fit_only'];assert m['config']==om['config'] and r['params']==prior['params']
    assert m['runtime_hash']==protocol['runtime_hash'] and m['runtime_hash']!=om['runtime_hash'] and m['candidate_protocol_sha256']==sha(docs/'protocol.json')
    for key in ('world_hash','graph_hash','profile_sha256','seed','months'):assert m[key]==om[key]
    assert sha(docs/'candidate_config.json')==protocol['config_sha256']
    for path,expected in protocol['preserved_original_files'].items():assert sha(ROOT/path)==expected,path
    bundle,old_bundle=read(run/'source_bundle.json'),read(old/'source_bundle.json');changed=[name for name,v in bundle['files'].items() if v['sha256']!=old_bundle['files'][name]['sha256']];assert changed==['tools/obsession_sim/structural.py'];assert bundle['observer_source']['epsilon_experiment.py']['sha256']==protocol['observer_sha256']
    names=[node['name'] for node in read(ROOT/'tmp/obsession_epsilon00175_full_20261112/inputs/graph/eu5_1337.json')['nodes']];old_fit,old_rows=fit(prior);new_fit,new_rows=fit(r);old_by={v['id']:v for v in old_rows}
    cases={label:dict(old=landing(old,node,names),new=landing(run,node,names)) for label,node in [('London',381),('Lisbon',2708),('Venice',18378)]}
    comparison=dict(scope='One v2 rule correction; no coefficient scan, no baseline adoption',old_fit=old_fit,new_fit=new_fit,fit_pairs=[dict(id=v['id'],target_year=v['target_year'],old_year=old_by[v['id']]['simulated_year'],new_year=v['simulated_year'],old_error_months=old_by[v['id']]['error_months'],new_error_months=v['error_months']) for v in new_rows],landings=cases,old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_violations=prior['violations'],new_violations=r['violations'],old_origin_front=read(old/'origin_front.json'),new_origin_front=read(run/'origin_front.json'),old_late_yemen=sum(v>0 for t,v in zip(read(old/'yemen_monthly.json')['months'],read(old/'yemen_monthly.json')['hot_counts']) if t>=3156),new_late_yemen=sum(v>0 for t,v in zip(read(run/'yemen_monthly.json')['months'],read(run/'yemen_monthly.json')['hot_counts']) if t>=3156),performance=dict(old_seconds=read(old/'completed.json')['elapsed_seconds'],new_seconds=done['elapsed_seconds'],old_U=prior['total_U'],new_U=r['total_U'],interpretation='Different model workloads, not an isolated CPU/Jomini benchmark'))
    staging=run/'replay';staging.mkdir(exist_ok=True);inventory=write_benchmarks(run,old,docs,staging);validation=dict(mode='any-hot v2 exposure correction',configuration_exact_to_v1=True,runtime_hash=m['runtime_hash'],runtime_changed_files=changed,world_graph_profile_seed_exact=True,original_scientific_hashes_unchanged=True,service_complete=True,months=6000,fit_only=True,run=protocol['candidate_run'],result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),goods={})
    for good in GOODS:
        data=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));before=json.loads(gzip.decompress((old/f'annual_{good}.json.gz').read_bytes()));assert data['masked_nodes']==[] and data['nodes']==before['nodes'] and data['custom_nodes']==before['custom_nodes'] and data['custom_values']==before['custom_values']
        for key in ('frames','x_frames','fatigue_frames','owner_frames'):assert len(data[key])==501 and [v['month'] for v in data[key]]==[v['month'] for v in before[key]]
        for i in range(501):
            owner=np.frombuffer(base64.b64decode(data['owner_frames'][i]['values_b64']),dtype='<i4');old_owner=np.frombuffer(base64.b64decode(before['owner_frames'][i]['values_b64']),dtype='<i4');x=np.frombuffer(base64.b64decode(data['x_frames'][i]['values_b64']),dtype='<u2');stage=np.frombuffer(data['frames'][i]['stages'].encode(),dtype=np.uint8);fat=np.frombuffer(base64.b64decode(data['fatigue_frames'][i]['values_b64']),dtype=np.uint8)
            assert np.array_equal(owner,old_owner) and len(x)==len(fat)==len(stage)==len(owner)==data['nodes'] and np.all(x[owner<0]==0) and np.all(stage[owner<0]==97) and np.all((stage>=97)&(stage<=103))
        validation['goods'][good]=dict(frames=501,mask=0,owners_exact=True,customs_unchanged=True,payload_exact_to_v1=sha(run/f'annual_{good}.json.gz')==sha(old/f'annual_{good}.json.gz'));shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz'):assert sha(oldpage/name)==protocol['v1_playback_files'][name]
    shutil.copyfile(oldpage/'map.json.gz',staging/'map.json.gz');original=oldpage/'original_index.html' if (oldpage/'original_index.html').exists() else oldpage/'index.html';assert sha(original)==protocol['v1_playback_files']['index.html'];template=original.read_text(encoding='utf-8');version=validation['result_sha256'][:16]+'-remote-v2';validation['cache_version']=version
    html=template.replace(read(old/'candidate_validation.json')['cache_version'],version).replace('咖啡任一热邻原型 · θ20 / J=.18','咖啡邻接修复v2 · θ20 / J=.18').replace('本页为邻接规则原型','本页为邻接修复验证')
    html=html.replace('</h1>','</h1><p><a href="any_hot_v1/">查看v1旧暴露规则</a> · 修复暴露层重复竞争衰减；亲和/政策保留，本地反应和市场仍保留竞争。</p>',1).replace('J=.18 ×接收修正','J=.18 ×亲和/政策（暴露不再÷竞争）')
    if "get('autoplay')" not in html:html=html.replace('await load();})().catch',"await load();if(new URLSearchParams(location.search).get('autoplay')==='1')start();})().catch")
    html=html.replace('</h1>','</h1><p><a href="benchmarks.html?v='+version+'"><strong>本轮完整benchmark逐条成绩：35目标＋8负约束＋7条件</strong></a> · <a href="benchmarks.json?v='+version+'">机器JSON</a></p>',1)
    assert "get('autoplay')" in html;(staging/'index.html').write_text(html,encoding='utf-8')
    if args.publish:
        receipt=run_checks(run/'remote_acceptance.json');assert receipt['runtime_hash']==m['runtime_hash'] and all(receipt['tests'][name]==sha(ROOT/name) for name in TESTS)
        # Real recorded returns must also show adjacent progress, not just toy success.
        assert all(any(n['first20'] is not None and not n['direct_remote_before_hot'] for n in case['new']['neighbors']) for case in cases.values()), 'Real remote landing propagation still fails; publication blocked'
        validation['mandatory_remote_acceptance']=receipt;validation['real_landing_contract_passed']=True
    validation['files']={v.name:dict(sha256=sha(v),bytes=v.stat().st_size) for v in staging.iterdir() if v.is_file() and v.name!='validation.json'};write(staging/'validation.json',validation);write(run/'candidate_validation.json',validation);write(docs/'comparison.json',comparison);write(docs/'validation.json',validation)
    if args.publish:
        for name in ('index.html','validation.json'):
            target=oldpage/('original_'+name)
            if not target.exists():shutil.copyfile(oldpage/name,target)
        old_html=template.replace('咖啡任一热邻原型','v1旧暴露规则（对照）').replace('href="normalized_continuous/"','href="../normalized_continuous/"').replace('href="p003_original_fatigue/"','href="../p003_original_fatigue/"').replace('href="baseline/"','href="../baseline/"').replace('</h1>','</h1><p><a href="../">查看邻接修复v2</a></p>',1);(oldpage/'index.html').write_text(old_html,encoding='utf-8');v=read(oldpage/'original_validation.json');v['navigation_only_update']=dict(data_unchanged=True,original_index='original_index.html');v['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);write(oldpage/'validation.json',v)
        for folder in ('normalized_continuous','p003_original_fatigue','baseline'):
            target=replay/folder
            for name in ('index.html','validation.json'):
                saved=target/('before_remote_fix_'+name)
                if not saved.exists():shutil.copyfile(target/name,saved)
            text=(target/'before_remote_fix_index.html').read_text(encoding='utf-8').replace('查看任一热邻J=.18原型','查看邻接修复v2').replace('</h1>','</h1><p><a href="../any_hot_v1/">查看v1旧暴露规则</a></p>',1);(target/'index.html').write_text(text,encoding='utf-8');v=read(target/'before_remote_fix_validation.json');v['v2_navigation_update']=dict(data_unchanged=True);v['files']['index.html']=dict(sha256=sha(target/'index.html'),bytes=(target/'index.html').stat().st_size);write(target/'validation.json',v)
        for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json','validation.json','index.html'):
            target=replay/(name+'.new');shutil.copyfile(staging/name,target);target.replace(replay/name)
        pointer=dict(kind='current published experiment; not accepted working baseline',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmarks_markdown=str((docs/'benchmarks.md').relative_to(ROOT)),benchmarks_json=str((docs/'benchmarks.json').relative_to(ROOT)),benchmark_totals=inventory['totals'])
        path=docs.parent/'current_published_run.json';temporary=path.with_suffix('.json.new');write(temporary,pointer);temporary.replace(path)
    print(json.dumps(dict(validated=True,published=args.publish,fit=new_fit,real_landings={name:sum(v['first20'] is not None for v in case['new']['neighbors']) for name,case in cases.items()},cache_version=version),ensure_ascii=False))

if __name__=='__main__':main()
