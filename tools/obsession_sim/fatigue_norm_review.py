"""Compare and publish the registered coffee-fatigue normalization experiment."""
from pathlib import Path
from copy import deepcopy
import argparse,base64,gzip,hashlib,json,shutil,sys
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .p003_review import fit,source_summary,region_summary
ROOT=Path(__file__).resolve().parents[2]
GOODS=('coffee','tea','tobacco')
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def samples(folder,graph):
    payload=json.loads(gzip.decompress((folder/'annual_coffee.json.gz').read_bytes()));names=['warsaw','riga','vienna','moscow','constantinople','novgorod','tabriz','isfahan','delhi','al_mukha','adan'];ids=[graph.index(name) for name in names]
    x=np.array([np.frombuffer(base64.b64decode(row['values_b64']),dtype='<u2')[ids] for row in payload['x_frames']],dtype=float)*(100/65535)
    f=np.array([np.frombuffer(base64.b64decode(row['values_b64']),dtype=np.uint8)[ids] for row in payload['fatigue_frames']],dtype=float)/255
    months=[row['month'] for row in payload['frames']];at=months.index(2796);result=[]
    for j,(name,v) in enumerate(zip(names,ids)):
        hot=np.flatnonzero(x[:,j]>=20);peak=int(x[:,j].argmax());first=int(hot[0]) if len(hot) else None;end=next((i for i in range(first+1,len(months)) if x[i,j]<20),None) if first is not None else None
        result.append(dict(name=name,node=v,x1570=float(x[at,j]),f1570=float(f[at,j]),first_annual_hot=months[first] if first is not None else None,first_annual_below20_after_first_hot=months[end] if end is not None else None,first_annual_hot_to_first_cold_months=months[end]-months[first] if end is not None else None,age_since_first_annual_hot_at1570_months=2796-months[first] if first is not None and months[first]<=2796 else None,peak_x=float(x[peak,j]),peak_month=months[peak],semantics='Annual quantized samples; threshold crossings are bracketed, not exact monthly lifetime'))
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--publish',action='store_true');args=parser.parse_args()
    docs=ROOT/'docs/design/obsession/experiments/coffee_fatigue_normalization';protocol=read(docs/'protocol.json');run=ROOT/protocol['candidate_run'];old=ROOT/protocol['comparison_run'];replay=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay';oldpage=replay/'p003_original_fatigue'
    started=read(run/'run_started.json');completed=read(run/'completed.json');result=read(run/'result.json');before=read(old/'result.json');old_started=read(old/'run_started.json')
    assert completed['manifest']==started and completed['service_complete'] and completed['months']==result['end_month']==6000 and result['fit_only']
    cfg=deepcopy(started['config']);assert cfg['fixed'].pop('coffee_fatigue_affinity_normalization') is True and cfg==old_started['config']
    assert result['params']==before['params']==started['config']['params']
    for key in ('world_hash','graph_hash','profile_sha256','seed','months'):assert started[key]==old_started[key],key
    assert started['runtime_hash']==protocol['runtime_hash'] and started['runtime_hash']!=old_started['runtime_hash']
    assert started['candidate_protocol_sha256']==sha(docs/'protocol.json') and sha(docs/'candidate_config.json')==protocol['config_sha256']
    for path,expected in protocol['preserved_original_files'].items():assert sha(ROOT/path)==expected,path
    bundle,old_bundle=read(run/'source_bundle.json'),read(old/'source_bundle.json');changed=[name for name,row in bundle['files'].items() if row['sha256']!=old_bundle['files'][name]['sha256']]
    assert changed==['tools/obsession_sim/local_excitable.py'] and bundle['observer_source']['epsilon_experiment.py']['sha256']==protocol['observer_sha256']
    old_fit,old_rows=fit(before);new_fit,rows=fit(result);old_by={row['id']:row for row in old_rows};pairs=[]
    for row in rows:
        prior=old_by[row['id']];pairs.append(dict(id=row['id'],name=row['name'],old_year=prior['simulated_year'],new_year=row['simulated_year'],target_year=row['target_year'],old_error_months=prior['error_months'],new_error_months=row['error_months']))
    common=[row for row in pairs if row['old_error_months'] is not None and row['new_error_months'] is not None]
    def yemen(folder):
        row=read(folder/'yemen_monthly.json');return dict(nodes=len(row['nodes']),late_any_hot_months=sum(count>0 for month,count in zip(row['months'],row['hot_counts']) if month>=3156))
    graph=read(ROOT/'tmp/obsession_epsilon00175_full_20261112/inputs/graph/eu5_1337.json');names=[row['name'] for row in graph['nodes']]
    comparison=dict(scope='One coffee-fatigue normalization trial against p003; no tradition, no holdout scoring, no global Sunni identity claim',change=protocol['change'],old_fit=old_fit,new_fit=new_fit,fit_pairs=pairs,common_errors=dict(improved=sum(abs(row['new_error_months'])<abs(row['old_error_months']) for row in common),worsened=sum(abs(row['new_error_months'])>abs(row['old_error_months']) for row in common),equal=sum(abs(row['new_error_months'])==abs(row['old_error_months']) for row in common)),old_violations=before['violations'],new_violations=result['violations'],old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_yemen=yemen(old),new_yemen=yemen(run),old_origin_front=read(old/'origin_front.json'),new_origin_front=read(run/'origin_front.json'),old_samples=samples(old,names),new_samples=samples(run,names))
    comparison['old_cities']=read(old/'diagnostic.json')['cities'];comparison['new_cities']=read(run/'diagnostic.json')['cities']
    staging=run/'replay';staging.mkdir(exist_ok=True);validation=dict(mode='coffee-fatigue normalization candidate',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],config_only_normalization_switch=True,world_graph_profile_seed_exact=True,runtime_same=False,runtime_hash=started['runtime_hash'],old_runtime_hash=old_started['runtime_hash'],runtime_changed_files=changed,original_scientific_hashes_unchanged=True,service_complete=True,months=6000,fit_only=True,result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),observer_sha256=protocol['observer_sha256'],operator_evidence_sha256=sha(docs/'operator_evidence.json'),goods={})
    for good in GOODS:
        data=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));prior=json.loads(gzip.decompress((old/f'annual_{good}.json.gz').read_bytes()))
        assert data['masked_nodes']==[] and data['nodes']==prior['nodes'] and data['custom_nodes']==prior['custom_nodes'] and data['custom_values']==prior['custom_values']
        for key in ('frames','x_frames','fatigue_frames','owner_frames'):assert len(data[key])==501 and [row['month'] for row in data[key]]==[row['month'] for row in prior[key]]
        for i in range(501):
            owner=np.frombuffer(base64.b64decode(data['owner_frames'][i]['values_b64']),dtype='<i4');previous=np.frombuffer(base64.b64decode(prior['owner_frames'][i]['values_b64']),dtype='<i4');assert np.array_equal(owner,previous)
            x=np.frombuffer(base64.b64decode(data['x_frames'][i]['values_b64']),dtype='<u2');fat=np.frombuffer(base64.b64decode(data['fatigue_frames'][i]['values_b64']),dtype=np.uint8);stage=np.frombuffer(data['frames'][i]['stages'].encode('ascii'),dtype=np.uint8)
            assert len(owner)==len(x)==len(fat)==len(stage)==data['nodes'] and np.all(x[owner<0]==0) and np.all(stage[owner<0]==97) and np.all((stage>=97)&(stage<=103))
        validation['goods'][good]=dict(frames=501,masked_nodes=0,owners_exact=True,customs_unchanged=True,unowned_effective_zero=True,payload_byte_exact_to_p003=sha(run/f'annual_{good}.json.gz')==sha(old/f'annual_{good}.json.gz'))
        shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz'):assert sha(oldpage/name)==protocol['p003_playback_files'][name]
    shutil.copyfile(oldpage/'map.json.gz',staging/'map.json.gz');original=oldpage/'original_index.html' if (oldpage/'original_index.html').exists() else oldpage/'index.html';assert sha(original)==protocol['p003_playback_files']['index.html'];template=original.read_text(encoding='utf-8')
    version=validation['result_sha256'][:16]+'-fatigue-norm';validation['cache_version']=version;old_version=read(old/'candidate_validation.json')['cache_version']
    html=template.replace(old_version,version).replace('p=.003减速试验','p=.003 · 咖啡疲劳归一试验')
    html=html.replace('<a href="baseline/">查看p=.00375原基线</a>','<a href="p003_original_fatigue/">查看p=.003原疲劳对照</a> · <a href="baseline/">查看p=.00375原基线</a>')
    html=html.replace('</h1>','</h1><p>仅咖啡正向疲劳积累按固定宗教亲和/2缩放；保留退潮机制，本次未加入持久传统或疲劳恢复。</p>',1)
    html=html.replace(" · '+names[good];"," · '+names[good]+(good==='coffee'?' · df+倍率：Christian .4/default .5/Muslim1':' · 本商品疲劳算子未改');")
    (staging/'index.html').write_text(html,encoding='utf-8');validation['files']={path.name:dict(sha256=sha(path),bytes=path.stat().st_size) for path in staging.iterdir() if path.is_file() and path.name!='validation.json'}
    validation['navigation_only_changes']='p003_original_fatigue and baseline indexes/validation get links; old bytes retained; gzip and scientific runs unchanged.'
    write(staging/'validation.json',validation);write(run/'candidate_validation.json',validation);write(docs/'validation.json',validation);write(docs/'comparison.json',comparison)
    if args.publish:
        for name in ('index.html','validation.json'):
            target=oldpage/('original_'+name)
            if not target.exists():shutil.copyfile(oldpage/name,target)
        old_html=template.replace('p=.003减速试验','p=.003原疲劳对照').replace('href="baseline/"','href="../baseline/"').replace('</h1>','</h1><p><a href="../">查看咖啡疲劳归一试验</a> · 本页保留p=.003原疲劳规则与完整数据。</p>',1)
        (oldpage/'index.html').write_text(old_html,encoding='utf-8');old_val=read(oldpage/'original_validation.json');old_val['navigation_only_update']=dict(original_index_sha256=sha(oldpage/'original_index.html'),data_unchanged=True);old_val['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);write(oldpage/'validation.json',old_val)
        baseline=replay/'baseline'
        for name in ('index.html','validation.json'):
            target=baseline/('before_normalization_'+name)
            if not target.exists():shutil.copyfile(baseline/name,target)
        bhtml=(baseline/'before_normalization_index.html').read_text(encoding='utf-8').replace('查看p=.003减速试验','查看咖啡疲劳归一试验').replace('</h1>','</h1><p><a href="../p003_original_fatigue/">查看p=.003原疲劳对照</a></p>',1);(baseline/'index.html').write_text(bhtml,encoding='utf-8');bval=read(baseline/'before_normalization_validation.json');bval['normalization_navigation_update']=dict(data_unchanged=True,previous_index='before_normalization_index.html');bval['files']['index.html']=dict(sha256=sha(baseline/'index.html'),bytes=(baseline/'index.html').stat().st_size);write(baseline/'validation.json',bval)
        for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','validation.json','index.html'):
            target=replay/(name+'.new');shutil.copyfile(staging/name,target);target.replace(replay/name)
    print(json.dumps(dict(validated=True,published=args.publish,fit=new_fit,cache_version=version),ensure_ascii=False))

if __name__=='__main__':main()
