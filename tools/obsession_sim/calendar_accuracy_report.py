"""Compare the accuracy preset with frozen old results; do not refit parameters."""
from pathlib import Path
import base64,gzip,hashlib,json
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'tmp/obsession_parameter_p008_T010_e002_20261111'
RUN=ROOT/'tmp/obsession_calendar_accuracy_20261111'
OUT=ROOT/'docs/design/obsession/experiments/calendar_accuracy'

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def main():
    old,new=read(OLD/'result.json'),read(RUN/'result.json');manifest=read(RUN/'manifest.json');validation=read(RUN/'validation.json')
    assert old['params']==new['params'] and old['world_hash']==new['world_hash'] and old['graph_hash']==new['graph_hash']
    assert new['budget_pass'] is None and new['budget_enforced'] is False
    rows=[]
    for label,result in [('old_budgeted_fifo_aggregate12',old),('calendar_fifo_aggregate1',new)]:
        targets=[r for r in result['milestones'] if r['grade'] in ('A','B')];assert len(targets)==24
        rows.append(dict(mode=label,reached=sum(r['simulated_month'] is not None for r in targets),within_tol=sum(r['within_tolerance'] for r in targets),within_2tol=sum(r['within_2tol'] for r in targets),p_order=result['p_order'],violations=result['violation_count'],peak_U=result['peak_U'],total_U=result['total_U'],p_K=result['p_K'],healthy=result['healthy'],sanity={g:{k:v for k,v in d.items() if k!='origin_countries'} for g,d in result['sanity'].items()},milestones=[{k:r[k] for k in ['id','good','target_year','simulated_year','within_tolerance','within_2tol']} for r in targets]))
    city=[]
    for label,folder in [('old_budgeted_fifo_aggregate12',ROOT/'tmp/obsession_local_causal_trace_20261111'),('calendar_fifo_aggregate1',RUN)]:
        meta=read(folder/'manifest.json');archive=np.load(folder/'trace.npz');d={k:archive[k] for k in archive.files};archive.close();index={v:j for j,v in enumerate(meta['ids'])}
        for center in [7348,2708,381]:
            j=index[center];hot=d['end_x'][:,j]>=20;hm=np.flatnonzero(hot);nodes=[]
            for v in [center]+meta['neighbors'][str(center)]:
                k=index[v];hits=np.flatnonzero(d['end_x'][:,k]>=20);times=np.flatnonzero(d['serve_count'][:,k]>0);gaps=[int(b-a) for a,b in zip(times[:-1],times[1:]) if np.all(hot[a:b+1])]
                nodes.append(dict(node=v,name=meta['names'][str(v)],first20_month_end=int(hits[0]) if len(hits) else None,first20_year=1337+int(hits[0])/12 if len(hits) else None,peak_x=float(d['end_x'][:,k].max()),hot_center_months=len(hm),services_when_center_hot=int(d['serve_count'][hm,k].sum()),hot_service_density=float(d['serve_count'][hm,k].mean()) if len(hm) else None,hot_contiguous_gaps=dict(Counter(gaps)),max_services_in_any_month=float(d['serve_count'][:,k].max())))
            city.append(dict(mode=label,center=center,nodes=nodes))
    frames={}
    for good in ['coffee','tea','tobacco']:
        path=OUT/'replay'/(good+'.json.gz');payload=json.loads(gzip.decompress(path.read_bytes()));mask=np.array(payload['masked_nodes'],dtype=int);custom=np.array([v for v in payload['custom_nodes'] if v not in payload['masked_nodes']],dtype=int)
        assert len(payload['frames'])==len(payload['x_frames'])==len(payload['fatigue_frames'])==501
        for s,q,f in zip(payload['frames'],payload['x_frames'],payload['fatigue_frames']):
            assert s['month']==q['month']==f['month'];x=np.frombuffer(base64.b64decode(q['values_b64']),dtype='<u2');fat=np.frombuffer(base64.b64decode(f['values_b64']),dtype='u1');assert len(x)==len(fat)==len(s['stages'])==20893
            assert np.all(x[mask]==0) and np.all(fat[mask]==0) and all(s['stages'][v]=='a' for v in mask)
            if len(custom):assert np.array_equal(x[custom],np.array([round(payload['custom_values'][str(v)]*65535/100) for v in custom],dtype='<u2'))
        frames[good]=dict(frames=501,nodes=20893,masked=len(mask),bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    service=read(RUN/'calendar_service_audit.json');assert all(frontier==served for rows0 in service.values() for _,frontier,served in rows0)
    report=dict(format='obsession.calendar-accuracy-comparison/1',budget_enforced=False,budget_pass=None,changes=dict(execution_mode=['budgeted_fifo','calendar_fifo'],aggregate_slices=[12,1],event_country_slice=[16,1]),scope='Same p/T/eps/beta and world. This comparison changes both queue capacity and aggregate batching; event scan overlay is inactive in S. Original in-place FIFO read order retained.',runs=rows,city_service=city,calendar_frontier_months={g:len(v) for g,v in service.items()},recording_validation=validation,frames=frames)
    (OUT/'comparison.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    preset=read(OUT/'selected_config.json');preset.update(status='current offline accuracy recommendation; complete seed0 observation, not historical acceptance',result_sha256=hashlib.sha256((RUN/'result.json').read_bytes()).hexdigest());(OUT/'selected_config.json').write_text(json.dumps(preset,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['仅seed0固定参数观察，非30seed正式矩阵；新版U只诊断，不适用旧预算通过/失败判定。','', '|指标|旧限流/12片|新不限流/逐月全量|','|---|---:|---:|']
    for title,key in [('到达/24','reached'),('容差命中/24','within_tol'),('2tol命中/24','within_2tol'),('次序','p_order'),('负约束违反','violations'),('p_K（S诊断）','p_K'),('峰值U（仅参考）','peak_U'),('总U（仅参考）','total_U')]:
        lines.append('|'+title+'|'+str(rows[0][key])+'|'+str(rows[1][key])+'|')
    lines += ['', '三中心月末轨迹与服务（各自全6000月中心x>=20月份为热期；一跳服务率）：','', '|模式/中心|中心首次20年份|一跳到达20|热期一跳服务率|','|---|---:|---:|---:|']
    labels={7348:'al_mukha',2708:'里斯本',381:'伦敦'}
    for c in city:
        neighbors=c['nodes'][1:];rate=neighbors[0]['hot_service_density'] if neighbors else None;year=c['nodes'][0]['first20_year']
        lines.append('|'+('新' if c['mode'].startswith('calendar') else '旧')+'/'+labels[c['center']]+'|'+('未达' if year is None else f'{year:.3f}')+'|'+str(sum(n['first20_month_end'] is not None for n in neighbors))+'/'+str(len(neighbors))+'|'+('无热期' if rate is None else f'{rate:.6f}')+'|')
    lines += ['', '完整逐靶、速度/覆盖、帧mask与服务数据见[comparison.json](experiments/calendar_accuracy/comparison.json)。每月frontier完成且无重复服务的运行断言已全部通过。当前仅撤除性能近似，不意味着历史正确。']
    doc=ROOT/'docs/design/obsession/35_Calendar_Accuracy_Mode.md';text=doc.read_text(encoding='utf-8');left=text.split('<!--RESULTS_START-->')[0];right=text.split('<!--RESULTS_END-->')[1];text=left+'<!--RESULTS_START-->\n'+'\n'.join(lines)+'\n<!--RESULTS_END-->'+right;text=text.replace('同参数seed0全世界运行中，结果段由本次run结束后填入','同参数seed0全世界观察与同次录帧已完成，结果如下').replace('新URL计划为','新URL为');doc.write_text(text,encoding='utf-8')
    for row in rows:print(row['mode'],row['reached'],row['within_tol'],row['within_2tol'],row['p_order'],row['violations'],row['peak_U'],flush=True)
    for c in city:
        print(c['mode'],c['center'],[(n['node'],n['first20_year'],n['hot_service_density']) for n in c['nodes']],flush=True)
if __name__=='__main__':main()
