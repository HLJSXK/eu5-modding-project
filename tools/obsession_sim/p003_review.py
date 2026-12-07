"""Validate, compare and optionally publish the single registered p=.003 trial."""
from pathlib import Path
from copy import deepcopy
import argparse,base64,gzip,hashlib,json,shutil,sys
if hasattr(sys.stdout,"reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8",errors="replace")
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
GOODS=('coffee','tea','tobacco')
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def first(x):
    hits=np.flatnonzero(x);return int(hits[0]) if len(hits) else None
def fit(result):
    rows=[r for r in result['milestones'] if r['split']=='fit' and r['grade'] in ('A','B') and r.get('scored',True)]
    assert len(rows)==24
    return dict(denominator=24,reached=sum(r['simulated_month'] is not None for r in rows),within_tol=sum(r['within_tolerance'] for r in rows),within_2tol=sum(r['within_2tol'] for r in rows),p_order=result['fit_p_order'],missing=[r['id'] for r in rows if r['simulated_month'] is None]),rows
def source_summary(folder):
    row=read(folder/'relay_monthly.json')['7348'];x=np.asarray(row['x']);origin=row['nodes'].index(7348);begin=row['source_start'];sx=x[:,origin];neighbors=[j for j,v in enumerate(row['nodes']) if v!=7348]
    hot=np.flatnonzero(sx>=20);first_hot=first(sx>=20);first_cold=next((t for t in range(first_hot+1,len(sx)) if sx[t]<20),len(sx)) if first_hot is not None else None
    return dict(start=begin,first20=first_hot,first100=first(sx>=100),last_hot=int(hot[-1]) if len(hot) else None,total_hot_months=len(hot),first_contiguous_hot_months=first_cold-first_hot if first_hot is not None else 0,neighbor_first20={str(row['nodes'][j]):first(x[:,j]>=20) for j in neighbors},neighbor_first_positive={str(row['nodes'][j]):first(x[:,j]>0) for j in neighbors},neighbor_first_six={str(row['nodes'][j]):first(x[:,j]>=6) for j in neighbors})
def region_summary(folder):
    result={}
    for key,row in read(folder/'region_monthly.json').items():
        shares=np.asarray(row['shares']);hot=np.asarray(row['met_half']);peak=int(np.argmax(shares));longest=length=0
        for v in hot:length=length+1 if v else 0;longest=max(longest,length)
        result[key]=dict(peak_fraction=float(shares[peak]),peak_month=row['months'][peak],first_half_month=row['months'][first(hot)] if np.any(hot) else None,total_half_months=int(hot.sum()),longest_half_months=longest)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--publish',action='store_true');args=parser.parse_args()
    docs=ROOT/'docs/design/obsession/experiments/p003_slowdown';protocol=read(docs/'protocol.json');run=ROOT/protocol['candidate_run'];old=ROOT/protocol['comparison_run'];replay=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay';baseline=replay/'baseline'
    completed=read(run/'completed.json');started=read(run/'run_started.json');result=read(run/'result.json');old_result=read(old/'result.json');old_started=read(old/'run_started.json')
    assert completed['months']==6000 and completed['service_complete'] and result['end_month']==6000 and result['fit_only']
    assert started==completed['manifest'] and started['change']=={'params.p':[.00375,.003]} and not started['reproduction']
    assert started['candidate_protocol_sha256']==sha(docs/'protocol.json')
    assert sha(docs/'candidate_config.json')==protocol['config_sha256']
    restored=deepcopy(started['config']);restored['params']['p']=.00375
    assert restored==old_started['config'] and started['config']['params']['p']==.003
    assert result['params']==started['config']['params'] and old_result['params']==old_started['config']['params']
    for key in ('world_hash','graph_hash','runtime_hash','profile_sha256','seed','months'):assert started[key]==old_started[key],key
    for path,expected in protocol['preserved_original_files'].items():assert sha(ROOT/path)==expected,path
    bundle=read(run/'source_bundle.json');assert bundle['observer_source']['epsilon_experiment.py']['sha256']==protocol['observer_sha256']
    old_fit,old_rows=fit(old_result);new_fit,new_rows=fit(result);old_by={r['id']:r for r in old_rows};pairs=[]
    for row in new_rows:
        before=old_by[row['id']];pairs.append(dict(id=row['id'],name=row['name'],good=row['good'],target_year=row['target_year'],old_year=before['simulated_year'],new_year=row['simulated_year'],old_error_months=before['error_months'],new_error_months=row['error_months'],arrival_delay_months=row['simulated_month']-before['simulated_month'] if row['simulated_month'] is not None and before['simulated_month'] is not None else None))
    common=[r for r in pairs if r['old_error_months'] is not None and r['new_error_months'] is not None]
    errors=dict(improved=sum(abs(r['new_error_months'])<abs(r['old_error_months']) for r in common),worsened=sum(abs(r['new_error_months'])>abs(r['old_error_months']) for r in common),equal=sum(abs(r['new_error_months'])==abs(r['old_error_months']) for r in common),lost=[r['id'] for r in pairs if r['old_year'] is not None and r['new_year'] is None],regained=[r['id'] for r in pairs if r['old_year'] is None and r['new_year'] is not None])
    front=read(run/'origin_front.json');old_front=read(ROOT/'docs/design/obsession/experiments/yemen_origin_front_review/summary.json');ring_pairs=[]
    for hop in range(1,7):
        before=[r for r in old_front['nodes'] if r['hop']==hop];after=[r for r in front['nodes'] if r['hop']==hop];assert {r['id'] for r in before}=={r['node'] for r in after};stats={}
        for label,old_label in [('positive','positive'),('six','excitation'),('hot','hot')]:
            a=[r['first'][old_label]-1319 for r in before if old_label in r['first']];b=[r[label]-front['origin_month'] for r in after if r[label] is not None];stats[label]=dict(old_min=min(a),old_max=max(a),new_min=min(b) if b else None,new_max=max(b) if b else None,reached=len(b))
        ring_pairs.append(dict(hop=hop,nodes=len(before),thresholds=stats))
    def remote(folder):return next((e for e in read(folder/'inputs.json') if e['good']=='coffee' and e['accepted'] and e['actual_delta']>0),None)
    def yemen(folder):
        row=read(folder/'yemen_monthly.json');return dict(nodes=len(row['nodes']),months_late_any_hot=sum(v>0 for t,v in zip(row['months'],row['hot_counts']) if t>=(1600-1337)*12))
    comparison=dict(scope='One registered p-only trial; R seed0; fit-only scoring, all locations visible; not historical certification',protocol='protocol.json',candidate_run=protocol['candidate_run'],baseline_run=protocol['comparison_run'],change=protocol['change'],old_fit=old_fit,new_fit=new_fit,error_comparison=errors,fit_pairs=pairs,old_violations=old_result['violations'],new_violations=result['violations'],old_source=source_summary(old),new_source=source_summary(run),origin_rings=ring_pairs,old_first_global_remote=remote(old),new_first_global_remote=remote(run),old_regions=region_summary(old),new_regions=region_summary(run),old_yemen=yemen(old),new_yemen=yemen(run),old_cities=read(old/'diagnostic.json')['cities'],new_cities=read(run/'diagnostic.json')['cities'])
    staging=run/'replay';staging.mkdir(exist_ok=True);validation=dict(mode='registered p=.003 candidate; full visibility',run=protocol['candidate_run'],baseline_run=protocol['comparison_run'],single_parameter_diff=True,original_scientific_files_unchanged=True,service_complete=True,months=6000,fit_only=True,world_graph_runtime_profile_seed_exact=True,observer_sha256=protocol['observer_sha256'],protocol_sha256=sha(docs/'protocol.json'),config_sha256=protocol['config_sha256'],source_bundle_sha256=sha(run/'source_bundle.json'),result_sha256=sha(run/'result.json'),goods={})
    for good in GOODS:
        data=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));before=json.loads(gzip.decompress((old/f'annual_{good}.json.gz').read_bytes()))
        assert data['masked_nodes']==[] and data['nodes']==before['nodes'] and data['custom_nodes']==before['custom_nodes'] and data['custom_values']==before['custom_values']
        for key in ('frames','x_frames','fatigue_frames','owner_frames'):
            assert len(data[key])==501 and [r['month'] for r in data[key]]==[r['month'] for r in before[key]]
        for i in range(501):
            owner=np.frombuffer(base64.b64decode(data['owner_frames'][i]['values_b64']),dtype='<i4');old_owner=np.frombuffer(base64.b64decode(before['owner_frames'][i]['values_b64']),dtype='<i4');assert np.array_equal(owner,old_owner)
            x=np.frombuffer(base64.b64decode(data['x_frames'][i]['values_b64']),dtype='<u2');f=np.frombuffer(base64.b64decode(data['fatigue_frames'][i]['values_b64']),dtype=np.uint8);assert len(owner)==len(x)==len(f)==data['nodes'];assert np.all(x[owner<0]==0)
            stages=np.frombuffer(data['frames'][i]['stages'].encode('ascii'),dtype=np.uint8);assert len(stages)==data['nodes'] and np.all((stages>=97)&(stages<=103)) and np.all(stages[owner<0]==97)
        validation['goods'][good]=dict(frames=501,first_month=0,last_month=5999,nodes=data['nodes'],masked_nodes=0,owners_exact_to_baseline=True,customs_unchanged=True,unowned_effective_x_and_stage_zero=True)
        shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz'):assert sha(baseline/name)==protocol['baseline_playback_files'][name]
    shutil.copyfile(baseline/'map.json.gz',staging/'map.json.gz')
    baseline_source=baseline/'original_index.html' if (baseline/'original_index.html').exists() else baseline/'index.html';assert sha(baseline_source)==protocol['baseline_playback_files']['index.html']
    template=baseline_source.read_text(encoding='utf-8');old_version=read(old/'display_validation.json')['cache_version'];version=validation['result_sha256'][:16]+'-p003';validation['cache_version']=version
    html=template.replace(old_version,version).replace('p=.00375','p=.003').replace('当前基线','p=.003减速试验')
    html=html.replace('<title>保留疲劳 · 传播动画</title>','<title>p=.003减速试验</title>').replace('</h1>','</h1><p><a href="baseline/">查看p=.00375原基线</a> · 本页为单参数候选实验，未采纳为正式基线。</p>',1)
    html=html.replace('只展示p=.003减速试验。','展示p=.003减速试验。').replace('旧实验仅保留文档总结。','原p=.00375全量回放可由页首链接查看。')
    (staging/'index.html').write_text(html,encoding='utf-8')
    validation['files']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'}
    validation['baseline_navigation_note']='Only baseline index/validation navigation metadata changes; original_index.html and original_validation.json preserve their bytes; all original scientific data and baseline gzip files unchanged.'
    write(staging/'validation.json',validation);write(run/'candidate_validation.json',validation);write(docs/'validation.json',validation);write(docs/'comparison.json',comparison)
    if args.publish:
        if not (baseline/'original_index.html').exists():shutil.copyfile(baseline/'index.html',baseline/'original_index.html')
        if not (baseline/'original_validation.json').exists():shutil.copyfile(baseline/'validation.json',baseline/'original_validation.json')
        old_html=template.replace('当前基线','p=.00375原基线').replace('<title>保留疲劳 · 传播动画</title>','<title>p=.00375原基线</title>').replace('</h1>','</h1><p><a href="../">查看p=.003减速试验</a> · 原工作基线完整数据，参数未变。</p>',1)
        (baseline/'index.html').write_text(old_html,encoding='utf-8');old_validation=read(baseline/'original_validation.json');old_validation['navigation_only_update']=dict(index_sha256=sha(baseline/'index.html'),original_index_sha256=sha(baseline/'original_index.html'),original_validation='original_validation.json',data_files_unchanged=True);old_validation['files']['index.html']=dict(sha256=sha(baseline/'index.html'),bytes=(baseline/'index.html').stat().st_size);write(baseline/'validation.json',old_validation)
        for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','validation.json','index.html'):
            target=replay/(name+'.new');shutil.copyfile(staging/name,target);target.replace(replay/name)
    print(json.dumps(dict(validated=True,published=args.publish,run=protocol['candidate_run'],fit=new_fit,errors=errors,cache_version=version),ensure_ascii=False))

if __name__=='__main__':main()
