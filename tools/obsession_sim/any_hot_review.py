"""Validate/compare the one coffee any-hot pull prototype, without event caching."""
from pathlib import Path
from copy import deepcopy
import argparse,base64,gzip,hashlib,json,shutil,sys
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .p003_review import fit,source_summary,region_summary
from .fatigue_norm_review import samples
ROOT=Path(__file__).resolve().parents[2]
GOODS=('coffee','tea','tobacco')
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--publish',action='store_true');args=parser.parse_args()
    docs=ROOT/'docs/design/obsession/experiments/coffee_any_hot_pull';protocol=read(docs/'protocol.json');run=ROOT/protocol['candidate_run'];old=ROOT/protocol['comparison_run'];replay=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay';oldpage=replay/'normalized_continuous'
    manifest=read(run/'run_started.json');completed=read(run/'completed.json');result=read(run/'result.json');old_result=read(old/'result.json');old_manifest=read(old/'run_started.json')
    assert completed['manifest']==manifest and completed['service_complete'] and completed['months']==result['end_month']==6000 and result['fit_only']
    cfg=deepcopy(manifest['config']);assert cfg['fixed'].pop('coffee_any_hot_adjacency') is True and cfg['fixed'].pop('coffee_any_hot_J')==.18 and cfg==old_manifest['config']
    assert result['params']==old_result['params']==manifest['config']['params']
    for key in ('world_hash','graph_hash','profile_sha256','seed','months'):assert manifest[key]==old_manifest[key]
    assert manifest['runtime_hash']==protocol['runtime_hash'] and manifest['candidate_protocol_sha256']==sha(docs/'protocol.json')
    assert sha(docs/'candidate_config.json')==protocol['config_sha256']
    for path,expected in protocol['preserved_original_files'].items():assert sha(ROOT/path)==expected,path
    bundle,old_bundle=read(run/'source_bundle.json'),read(old/'source_bundle.json');changed=[name for name,row in bundle['files'].items() if row['sha256']!=old_bundle['files'][name]['sha256']]
    assert set(changed)=={'tools/obsession_sim/core.py','tools/obsession_sim/structural.py','tools/obsession_sim/local_excitable.py'}
    assert bundle['observer_source']['epsilon_experiment.py']['sha256']==protocol['observer_sha256']
    old_fit,old_rows=fit(old_result);new_fit,rows=fit(result);old_by={r['id']:r for r in old_rows};pairs=[]
    for row in rows:
        prior=old_by[row['id']];pairs.append(dict(id=row['id'],name=row['name'],target_year=row['target_year'],old_year=prior['simulated_year'],new_year=row['simulated_year'],old_error_months=prior['error_months'],new_error_months=row['error_months']))
    common=[r for r in pairs if r['old_error_months'] is not None and r['new_error_months'] is not None]
    def first_remote(folder):return next((r for r in read(folder/'inputs.json') if r['good']=='coffee' and r['accepted'] and r['actual_delta']>0),None)
    def yemen(folder):
        row=read(folder/'yemen_monthly.json');return dict(nodes=len(row['nodes']),late_hot_months=sum(n>0 for t,n in zip(row['months'],row['hot_counts']) if t>=3156))
    graph=read(ROOT/'tmp/obsession_epsilon00175_full_20261112/inputs/graph/eu5_1337.json');names=[r['name'] for r in graph['nodes']]
    comparison=dict(scope='One coffee-only any-hot pull semantic experiment; no event cache or baseline adoption',semantics=protocol['semantics'],local_limitations=protocol['warnings'],old_fit=old_fit,new_fit=new_fit,fit_pairs=pairs,common_errors=dict(improved=sum(abs(r['new_error_months'])<abs(r['old_error_months']) for r in common),worsened=sum(abs(r['new_error_months'])>abs(r['old_error_months']) for r in common),equal=sum(abs(r['new_error_months'])==abs(r['old_error_months']) for r in common)),old_violations=old_result['violations'],new_violations=result['violations'],old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_yemen=yemen(old),new_yemen=yemen(run),old_origin_front=read(old/'origin_front.json'),new_origin_front=read(run/'origin_front.json'),old_samples=samples(old,names),new_samples=samples(run,names),old_cities=read(old/'diagnostic.json')['cities'],new_cities=read(run/'diagnostic.json')['cities'],old_first_remote=first_remote(old),new_first_remote=first_remote(run),performance=dict(old_complete_seconds=read(old/'completed.json')['elapsed_seconds'],new_complete_seconds=completed['elapsed_seconds'],old_model_U=old_result['total_U'],new_model_U=result['total_U'],new_adjacency_audit=read(run/'any_hot_audit.json'),note='Different trajectories/workloads; wall time is not a kernel speedup benchmark. Legacy full-degree U tariff plus explicit snapshot cost is not CPU/Jomini profiling.'))
    staging=run/'replay';staging.mkdir(exist_ok=True);validation=dict(mode='coffee any-hot20 J.18 monthly snapshot prototype',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],only_registered_config_changes=True,world_graph_profile_seed_exact=True,runtime_hash=manifest['runtime_hash'],changed_runtime_files=changed,original_scientific_hashes_unchanged=True,service_complete=True,months=6000,fit_only=True,result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),goods={})
    for good in GOODS:
        data=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));prior=json.loads(gzip.decompress((old/f'annual_{good}.json.gz').read_bytes()))
        assert data['masked_nodes']==[] and data['nodes']==prior['nodes'] and data['custom_nodes']==prior['custom_nodes'] and data['custom_values']==prior['custom_values']
        for key in ('frames','x_frames','fatigue_frames','owner_frames'):assert len(data[key])==501 and [r['month'] for r in data[key]]==[r['month'] for r in prior[key]]
        for i in range(501):
            owner=np.frombuffer(base64.b64decode(data['owner_frames'][i]['values_b64']),dtype='<i4');prior_owner=np.frombuffer(base64.b64decode(prior['owner_frames'][i]['values_b64']),dtype='<i4');assert np.array_equal(owner,prior_owner)
            x=np.frombuffer(base64.b64decode(data['x_frames'][i]['values_b64']),dtype='<u2');fat=np.frombuffer(base64.b64decode(data['fatigue_frames'][i]['values_b64']),dtype=np.uint8);stage=np.frombuffer(data['frames'][i]['stages'].encode('ascii'),dtype=np.uint8)
            assert len(owner)==len(x)==len(fat)==len(stage)==data['nodes'] and np.all(x[owner<0]==0) and np.all(stage[owner<0]==97) and np.all((stage>=97)&(stage<=103))
        validation['goods'][good]=dict(frames=501,mask=0,owners_exact=True,customs_unchanged=True,unowned_effective_zero=True,payload_byte_exact_to_parent=sha(run/f'annual_{good}.json.gz')==sha(old/f'annual_{good}.json.gz'))
        shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz'):assert sha(oldpage/name)==protocol['continuous_playback_files'][name]
    shutil.copyfile(oldpage/'map.json.gz',staging/'map.json.gz');old_index=oldpage/'original_index.html' if (oldpage/'original_index.html').exists() else oldpage/'index.html';assert sha(old_index)==protocol['continuous_playback_files']['index.html'];template=old_index.read_text(encoding='utf-8')
    version=validation['result_sha256'][:16]+'-any-hot';validation['cache_version']=version;old_version=read(old/'candidate_validation.json')['cache_version'];html=template.replace(old_version,version).replace('p=.003 · 咖啡疲劳归一试验','咖啡任一热邻原型 · θ20 / J=.18')
    html=html.replace('</h1>','</h1><p><a href="normalized_continuous/">查看原连续邻接＋疲劳归一对照</a> · 本轮仅咖啡邻接改为月初热邻资格，任一热邻只给一份固定小剂量；J独立于p，不是直接设置x20。</p>',1)
    html=html.replace('本页为单参数候选实验','本页为邻接规则原型').replace('仅咖啡正向疲劳积累按固定宗教亲和/2缩放；保留退潮机制，本次未加入持久传统或疲劳恢复。','沿用上一版咖啡疲劳规则，未加入持久传统或疲劳恢复。')
    html=html.replace(" · '+names[good]+(good==='coffee'", " · '+names[good]+(good==='coffee'?' · any-hot x≥20 / J=.18 ×接收修正 / 月初资格':' · 原连续邻接 p=.003')+(good==='coffee'")
    (staging/'index.html').write_text(html,encoding='utf-8');validation['files']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'}
    write(staging/'validation.json',validation);write(run/'candidate_validation.json',validation);write(docs/'validation.json',validation);write(docs/'comparison.json',comparison)
    if args.publish:
        for name in ('index.html','validation.json'):
            saved=oldpage/('original_'+name)
            if not saved.exists():shutil.copyfile(oldpage/name,saved)
        old_html=template.replace('p=.003 · 咖啡疲劳归一试验','原连续邻接＋咖啡疲劳归一对照').replace('href="p003_original_fatigue/"','href="../p003_original_fatigue/"').replace('href="baseline/"','href="../baseline/"').replace('</h1>','</h1><p><a href="../">查看任一热邻J=.18原型</a></p>',1)
        (oldpage/'index.html').write_text(old_html,encoding='utf-8');val=read(oldpage/'original_validation.json');val['navigation_only_update']=dict(original_index_sha256=sha(oldpage/'original_index.html'),data_unchanged=True);val['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);write(oldpage/'validation.json',val)
        for folder in ('p003_original_fatigue','baseline'):
            target=replay/folder
            for name in ('index.html','validation.json'):
                saved=target/('before_any_hot_'+name)
                if not saved.exists():shutil.copyfile(target/name,saved)
            text=(target/'before_any_hot_index.html').read_text(encoding='utf-8').replace('查看咖啡疲劳归一试验','查看任一热邻J=.18原型').replace('</h1>','</h1><p><a href="../normalized_continuous/">查看连续邻接＋疲劳归一对照</a></p>',1);(target/'index.html').write_text(text,encoding='utf-8');val=read(target/'before_any_hot_validation.json');val['any_hot_navigation_update']=dict(data_unchanged=True,previous_index='before_any_hot_index.html');val['files']['index.html']=dict(sha256=sha(target/'index.html'),bytes=(target/'index.html').stat().st_size);write(target/'validation.json',val)
        for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','validation.json','index.html'):
            target=replay/(name+'.new');shutil.copyfile(staging/name,target);target.replace(replay/name)
    print(json.dumps(dict(validated=True,published=args.publish,fit=new_fit,cache_version=version),ensure_ascii=False))

if __name__=='__main__':main()
