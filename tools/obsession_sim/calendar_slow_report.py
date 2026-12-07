"""Fixed-calendar baseline/candidate evidence; never uses performance to rank runs."""
from pathlib import Path
import base64,gzip,hashlib,json
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/design/obsession/experiments/calendar_slowdown'
RUNS=[('baseline',ROOT/'tmp/obsession_calendar_accuracy_20261111'),('p006_T009',ROOT/'tmp/obsession_calendar_slow_p006_T009_20261111'),('p0048_T008',ROOT/'tmp/obsession_calendar_slow_p0048_T008_20261111'),('p004_T006',ROOT/'tmp/obsession_calendar_slow_p004_T006_20261111'),('hazard_c1_o100',ROOT/'tmp/obsession_calendar_hazard_hazard_c1_o100_20261111')]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def main():
    base_m=read(RUNS[0][1]/'manifest.json');base_r=read(RUNS[0][1]/'result.json');rows=[]
    for name,folder in RUNS:
        if not (folder/'validation.json').exists():continue
        m=read(folder/'manifest.json');r=read(folder/'result.json');v=read(folder/'validation.json');cfg=m['actual_config'];assert cfg['fixed']['execution_mode']=='calendar_fifo' and cfg['fixed']['aggregate_slices']==cfg['fixed']['event_country_slice']==1 and cfg['fixed']['local_excitable_eps']==.002
        assert m['runtime_hash']==base_m['runtime_hash'] and r['world_hash']==base_r['world_hash'] and r['budget_enforced'] is False and r['budget_pass'] is None
        reversed_cfg=json.loads(json.dumps(cfg))
        if name.startswith('hazard_'):
            reversed_cfg['params']['lambda_contact']=base_m['actual_config']['params']['lambda_contact'];reversed_cfg['params']['lambda_ownership']=base_m['actual_config']['params']['lambda_ownership']
        else:
            reversed_cfg['params']['p']=base_m['actual_config']['params']['p'];reversed_cfg['fixed']['local_excitable_T']=base_m['actual_config']['fixed']['local_excitable_T']
        assert reversed_cfg==base_m['actual_config']
        targets=[t for t in r['milestones'] if t['grade'] in ['A','B']];assert len(targets)==24
        a=np.load(folder/'trace.npz');x=a['end_x'];f=a['end_f'];count=a['serve_count'];ix={node:j for j,node in enumerate(m['ids'])};events=read(folder/'events.json');cities=[]
        for center in [7348,2708,381]:
            j=ix[center];first_event=min((e for e in events if e['node']==center and e['accepted']),key=lambda e:e['month'],default=None);start=int(np.flatnonzero(a['source'][:,j]>0)[0]) if center==7348 else min((e['month'] for e in events if e['node']==center and e['accepted']),default=0);end=min(6000,start+480);nodes=[];nj=m['neighbors'][str(center)]
            for node in [center]+nj:
                k=ix[node];hits=np.flatnonzero(x[:,k]>=20);local=np.flatnonzero(x[start:end,k]>=20);hot=x[:,j]>=20
                nodes.append(dict(node=node,name=m['names'][str(node)],first20_month=int(hits[0]) if len(hits) else None,first20_year=1337+int(hits[0])/12 if len(hits) else None,first20_after_landing=int(local[0]) if len(local) else None,peak_x=float(x[:,k].max()),hot_center_service_rate=float(count[hot,k].mean()) if np.any(hot) else None,max_services_per_month=float(count[:,k].max()),month_end_hot_before_landing=bool(np.any(x[:start,k]>=20)),hot_months_before_landing=int(np.sum(x[:start,k]>=20)),x_at_start_of_landing_month=float(a['start_x'][start,k])))
            nidx=[ix[v] for v in nj];warm=(x[start:end,nidx]>=20).sum(axis=1);allhot=warm==len(nidx);longest=streak=0
            for flag in allhot:
                streak=streak+1 if flag else 0;longest=max(longest,streak)
            cities.append(dict(center=center,first_accepted_event=None if first_event is None else {k:first_event[k] for k in ['month','kind','old_x','new_x','first20_before']},landing_month=start,window_months=end-start,max_simultaneous_hot_neighbors=int(warm.max()),first_all_neighbors_hot_month=int(start+np.flatnonzero(allhot)[0]) if np.any(allhot) else None,longest_all_neighbors_hot_months=longest,isolated_center_hot_months=int(np.sum((x[start:end,j]>=20)&(warm==0))),nodes=nodes,neighbors_in_first240=sum(n['first20_after_landing'] is not None and n['first20_after_landing']<240 for n in nodes[1:]),neighbors_in_first480=sum(n['first20_after_landing'] is not None for n in nodes[1:])))
        sanity={g:{k:value for k,value in d.items() if k!='origin_countries'} for g,d in r['sanity'].items()}
        row=dict(name=name,lambda_contact=cfg['params']['lambda_contact'],lambda_ownership=cfg['params']['lambda_ownership'],parameter_family='hazard_only' if name.startswith('hazard_') else 'p_T_only' if name!='baseline' else 'baseline',p=cfg['params']['p'],T=cfg['fixed']['local_excitable_T'],eps=.002,budget_enforced=False,budget_pass=None,actual_config=cfg,result_sha256=hashlib.sha256((folder/'result.json').read_bytes()).hexdigest(),manifest_sha256=hashlib.sha256((folder/'manifest.json').read_bytes()).hexdigest(),reached=sum(t['simulated_year'] is not None for t in targets),within_tol=sum(t['within_tolerance'] for t in targets),within_2tol=sum(t['within_2tol'] for t in targets),p_order=r['p_order'],violations=r['violation_count'],violation_names=[v[0] for v in r['violations']],p_K=r['p_K'],healthy=r['healthy'],sanity=sanity,peak_U_reference_only=r['peak_U'],elapsed_seconds=r['elapsed_seconds'],cities=cities,milestones=[{k:t[k] for k in ['id','good','name','where','target_year','simulated_year','error_months','tolerance_months','within_tolerance','within_2tol']} for t in targets],validation=v)
        row['selection_status']='baseline_current_recommendation' if name=='baseline' else 'failed_early_Lisbon_relay_not_selected' if name in ('p006_T009','p0048_T008') else 'selected_validated_slowdown_by_root_audit' if name=='p004_T006' else 'requires_true_same_wave_relay_review_not_automatically_selected'
        rows.append(row);print(name,'arrived/tol/2tol/order/violations',row['reached'],row['within_tol'],row['within_2tol'],row['p_order'],row['violations'],'C50',{g:d['C50'] for g,d in sanity.items()},'local',[(c['center'],c['neighbors_in_first240'],c['neighbors_in_first480']) for c in cities],flush=True)
        if name!='baseline':
            site=ROOT/('docs/design/obsession/experiments/calendar_slowdown/'+name+'/replay')
            for good in ['coffee','tea','tobacco']:
                data=json.loads(gzip.decompress((site/(good+'.json.gz')).read_bytes()));mask=np.asarray(data['masked_nodes'],dtype=int);assert len(data['frames'])==501
                for sf,qf,ff in zip(data['frames'],data['x_frames'],data['fatigue_frames']):
                    assert sf['month']==qf['month']==ff['month'];q=np.frombuffer(base64.b64decode(qf['values_b64']),dtype='<u2');fat=np.frombuffer(base64.b64decode(ff['values_b64']),dtype=np.uint8);assert len(q)==len(fat)==len(sf['stages'])==20893;assert np.all(q[mask]==0) and np.all(fat[mask]==0) and all(sf['stages'][i]=='a' for i in mask)
    (OUT/'comparison.json').write_text(json.dumps(dict(format='obsession.calendar-slow-comparison/1',scope='One paired seed0 per candidate, same unbudgeted monthly runtime/world; no heldout grades and no U acceptance gate.',runs=rows,partial_trials=[read(folder/'termination.json') for _,folder in RUNS if (folder/'termination.json').exists()]),ensure_ascii=False,indent=2),encoding='utf-8')
    lines=[f'三组p/T已有{len(rows)-1}组完整结果；hazard替代因找到合格p/T而提前结束，仅保留checkpoint，未作全图计分。仅同世界配对seed0，不是30seed正式benchmark；所有模式仍不限流/完整月统计，U不作排名或门槛。','', '|方案 p/T；λc/λo|到达/24|tol / 2tol|次序|负约束|烟草C50|','|---|---:|---:|---:|---:|---:|']
    for row in rows:lines.append(f"|{row['name']} {row['p']:g}/{row['T']:g}；{row['lambda_contact']:g}/{row['lambda_ownership']:g}|{row['reached']}|{row['within_tol']} / {row['within_2tol']}|{row['p_order']:.6f}|{row['violations']}|{row['sanity']['tobacco']['C50']:.6f}|")
    lines += ['', '落点接力是每组真实全图月末轨迹，窗口从其首次实际接受输入（源为首次source供给）开始480月；下表同时列240月，不将延迟接力伪称原首波。','', '|p/T、中心|240月内邻居到达|480月内邻居到达|最多同时热邻居|五邻同时热最长月数|','|---|---:|---:|---:|---:|']
    labels={7348:'源',2708:'里斯本',381:'伦敦'}
    for row in rows:
        for city in row['cities']:
            n=len(city['nodes'])-1
            lines.append(f"|{row['name']} {labels[city['center']]}|{city['neighbors_in_first240']}/{n}|{city['neighbors_in_first480']}/{n}|{city['max_simultaneous_hot_neighbors']}|{city['longest_all_neighbors_hot_months']}|")
    lines += ['', '不能省略已有偏晚靶：']
    for row in rows:
        target=next(t for t in row['milestones'] if t['id']=='coffee_4');missing=[t['id'] for t in row['milestones'] if t['simulated_year'] is None];got='未达' if target['simulated_year'] is None else f"{target['simulated_year']:.3f}年（误差{target['error_months']/12:+.2f}年）"
        lines.append(f"- {row['name']} p={row['p']:g}/T={row['T']:g}：coffee4巴尔干实际{got}；未达靶{missing}。")
    lines += ['', '**p=.006/T=.09与p=.0048/T=.08均因真实里斯本早期接力失败而未采用。第三p=.004/T=.06经完整全图与源/两城同波接力验证后已选定；新8774默认该方案，旧8773保留p=.008/T=.10月度基线。**', '', '完整24靶实际范围/误差、三商品V_land/C50、月度接力和校验见[comparison.json](experiments/calendar_slowdown/comparison.json)。无预算模式没有恢复任何性能限制，也未修改历史年份或地区。']
    doc=ROOT/'docs/design/obsession/36_Calendar_Slowdown_Tuning.md'
    if doc.exists():
        text=doc.read_text(encoding='utf-8');left=text.split('<!--RESULTS_START-->')[0];right=text.split('<!--RESULTS_END-->')[1];doc.write_text(left+'<!--RESULTS_START-->\n'+'\n'.join(lines)+'\n<!--RESULTS_END-->'+right,encoding='utf-8')

if __name__=='__main__':main()
