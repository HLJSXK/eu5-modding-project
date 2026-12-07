"""Release the single low-affinity, already-hot fatigue-duration trial."""
from pathlib import Path
from copy import deepcopy
import argparse,base64,gzip,hashlib,json,re,shutil,sys
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .p003_review import fit,source_summary,region_summary
from .fatigue_norm_review import samples
from .remote_neighbor_review import write_benchmarks,landing
from .remote_propagation_acceptance import run_checks,TESTS
from .graph import load_json
from .metrics import resolve_nodes
ROOT=Path(__file__).resolve().parents[2]
GOODS=('coffee','tea','tobacco')
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def preserved_hash_evidence(protocol):
    audit_path=ROOT/'docs/design/obsession/cleanup_20261113/retired_files.json';audit=read(audit_path) if audit_path.exists() else {};retired=[];live=[]
    if audit and Path(audit['workspace']).resolve()!=ROOT.resolve():raise ValueError('Retirement audit belongs to another workspace')
    for name,expected in protocol['preserved_original_files'].items():
        path=ROOT/name
        if path.is_file():assert sha(path)==expected,name;live.append(name)
        else:
            evidence=audit.get('retired_files',{}).get(name)
            if not evidence or evidence.get('status')!='deleted' or not evidence.get('pre_delete_hash_verified') or evidence.get('sha256')!=expected:raise FileNotFoundError('Missing original file without verified retirement evidence: '+name)
            retired.append(name)
    return dict(live_verified=live,retired_hash_evidence=retired,audit=str(audit_path.relative_to(ROOT)) if retired else None)
def retired_links(text,replay,prefix=''):
    for folder in ('any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'):
        marker=replay/folder/'retired.json'
        if marker.exists() and read(marker).get('status')=='retired':
            pattern=r'(<a href="'+re.escape(prefix+folder+'/')+r'">)(.*?)(</a>)'
            text=re.sub(pattern,lambda m:m[1]+m[2]+'（原始回放已清理）'+m[3] if '已清理' not in m[2] else m[0],text)
    return text
def hot_summary(hot,weights,months):
    shares=hot@weights/weights.sum();peak=int(np.argmax(shares));ever=hot.any(axis=0);first=np.array([int(np.flatnonzero(hot[:,j])[0]) if ever[j] else -1 for j in range(hot.shape[1])]);lengths=[];censored=0
    for j in np.flatnonzero(ever):
        end=first[j]
        while end<len(hot) and hot[end,j]:end+=1
        lengths.append(end-first[j]);censored+=end==len(hot)
    pct=lambda mask:float(weights[mask].sum()/weights.sum())
    return dict(ever_population_fraction=pct(ever),peak_fraction=float(shares[peak]),peak_month=int(months[peak]),median_first_hot_samples=float(np.median(lengths)) if lengths else None,first_segment_right_censored_n=int(censored),peak_partition=dict(hot=pct(hot[peak]),previous_hot_now_cold=pct((~hot[peak])&(first>=0)&(first<peak)),future_first_hot=pct((~hot[peak])&(first>peak)),never_hot=pct(~ever)))
def coverage(folder,graph):
    row=read(folder/'region_monthly.json')['coffee_4'];assert len(row['population_versions'])==1;weights=np.array(row['population_versions'][0]['values']);hot=np.array([np.unpackbits(np.frombuffer(base64.b64decode(v),dtype=np.uint8),bitorder='little')[:len(weights)] for v in row['hot_bits']],dtype=bool);result={'balkan_exact_monthly_x20':hot_summary(hot,weights,row['months'])}
    base=read(folder/'inputs/R_base.json')['snapshot'];pop=np.array([base['locations'][n]['population'] for n in graph.names]);targets={r['id']:r for r in read(ROOT/'tools/obsession_sim/regional_targets.json')['targets']}
    for good,ids in [('coffee',['coffee_7']),('tea',['tea_8','tea_9'])]:
        data=json.loads(gzip.decompress((folder/f'annual_{good}.json.gz').read_bytes()));months=[r['month'] for r in data['frames']];vs=resolve_nodes(graph,targets[ids[0]]);q=np.array([np.frombuffer(base64.b64decode(v['values_b64']),dtype='<u2')[vs] for v in data['x_frames']])
        for key in ids:
            hot=q>0 if targets[key]['threshold']=='positive' else q>=13107;result[key+'_annual']=hot_summary(hot,pop[vs],months);result[key+'_annual']['precision']='Annual observed values; positive is quantized and not exact monthly contact coverage'
    return result
def relay_spans(folder):
    results={}
    for center,row in read(folder/'relay_monthly.json').items():
        x=np.array(row['x']);points=[]
        for j,v in enumerate(row['nodes']):
            durations={}
            for threshold in (20,45,70):
                hot=x[:,j]>=threshold;hits=np.flatnonzero(hot)
                if len(hits):
                    start=int(hits[0]);end=start
                    while end<len(hot) and hot[end]:end+=1
                    durations[str(threshold)]=dict(first=start,first_cold=end if end<len(hot) else None,observed_months=end-start,right_censored=end==len(hot))
            points.append(dict(node=v,first_segments=durations))
        results[center]=points
    return results

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--publish',action='store_true');args=parser.parse_args()
    docs=ROOT/'docs/design/obsession/experiments/hot_fatigue_duration';protocol=read(docs/'protocol.json');run=ROOT/protocol['candidate_run'];old=ROOT/protocol['comparison_run'];replay=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay';oldpage=replay/'any_hot_v2'
    manifest=read(run/'run_started.json');done=read(run/'completed.json');result=read(run/'result.json');before=read(old/'result.json');old_manifest=read(old/'run_started.json');cfg=deepcopy(manifest['config'])
    assert cfg['fixed'].pop('coffee_hot_fatigue_multiplier')==.7 and cfg==old_manifest['config'];assert done['manifest']==manifest and done['service_complete'] and done['months']==result['end_month']==6000 and result['fit_only'];assert result['params']==before['params']
    assert manifest['runtime_hash']==protocol['runtime_hash'] and manifest['candidate_protocol_sha256']==sha(docs/'protocol.json') and sha(docs/'candidate_config.json')==protocol['config_sha256']
    for key in ('world_hash','graph_hash','profile_sha256','seed','months'):assert manifest[key]==old_manifest[key]
    preserved=preserved_hash_evidence(protocol)
    bundle,old_bundle=read(run/'source_bundle.json'),read(old/'source_bundle.json');changed=[name for name,row in bundle['files'].items() if row['sha256']!=old_bundle['files'][name]['sha256']];assert changed==['tools/obsession_sim/local_excitable.py'];assert bundle['observer_source']['epsilon_experiment.py']['sha256']==protocol['observer_sha256']
    graph=load_json(run/'inputs/graph/eu5_1337.json');old_fit,old_rows=fit(before);new_fit,rows=fit(result);old_by={r['id']:r for r in old_rows}
    def late(folder):
        row=read(folder/'yemen_monthly.json');return sum(v>0 for t,v in zip(row['months'],row['hot_counts']) if t>=3156)
    comparison=dict(scope='Only low static religion-prior coffee groups already hot at month start; H.7 positive fatigue trial; no tradition/recovery/event cache',old_fit=old_fit,new_fit=new_fit,fit_pairs=[dict(id=r['id'],target_year=r['target_year'],old_year=old_by[r['id']]['simulated_year'],new_year=r['simulated_year'],old_error_months=old_by[r['id']]['error_months'],new_error_months=r['error_months']) for r in rows],old_coverage=coverage(old,graph),new_coverage=coverage(run,graph),old_relay_spans=relay_spans(old),new_relay_spans=relay_spans(run),old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_samples=samples(old,graph.names),new_samples=samples(run,graph.names),old_cities=read(old/'diagnostic.json')['cities'],new_cities=read(run/'diagnostic.json')['cities'],old_origin_front=read(old/'origin_front.json'),new_origin_front=read(run/'origin_front.json'),old_violations=before['violations'],new_violations=result['violations'],old_late_yemen=late(old),new_late_yemen=late(run),landings={name:dict(old=landing(old,v,graph.names),new=landing(run,v,graph.names)) for name,v in [('London',381),('Lisbon',2708),('Venice',18378)]},performance=dict(old_seconds=read(old/'completed.json')['elapsed_seconds'],new_seconds=done['elapsed_seconds'],old_U=before['total_U'],new_U=result['total_U'],note='Different trajectories/workloads; no isolated CPU/Jomini speed conclusion'))
    staging=run/'replay';staging.mkdir(exist_ok=True);inventory=write_benchmarks(run,old,docs,staging);validation=dict(mode='low-affinity hot-phase H.7 trial',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],runtime_hash=manifest['runtime_hash'],changed_runtime_files=changed,only_H_config_difference=True,world_graph_profile_seed_exact=True,original_scientific_hashes_unchanged=True,service_complete=True,months=6000,fit_only=True,result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),goods={})
    for good in GOODS:
        data=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));prior=json.loads(gzip.decompress((old/f'annual_{good}.json.gz').read_bytes()));assert data['masked_nodes']==[] and data['nodes']==prior['nodes'] and data['custom_nodes']==prior['custom_nodes'] and data['custom_values']==prior['custom_values']
        for key in ('frames','x_frames','fatigue_frames','owner_frames'):assert len(data[key])==501 and [r['month'] for r in data[key]]==[r['month'] for r in prior[key]]
        for i in range(501):
            owner=np.frombuffer(base64.b64decode(data['owner_frames'][i]['values_b64']),dtype='<i4');old_owner=np.frombuffer(base64.b64decode(prior['owner_frames'][i]['values_b64']),dtype='<i4');x=np.frombuffer(base64.b64decode(data['x_frames'][i]['values_b64']),dtype='<u2');f=np.frombuffer(base64.b64decode(data['fatigue_frames'][i]['values_b64']),dtype=np.uint8);stage=np.frombuffer(data['frames'][i]['stages'].encode(),dtype=np.uint8);assert np.array_equal(owner,old_owner) and len(x)==len(f)==len(stage)==len(owner)==data['nodes'] and np.all(x[owner<0]==0) and np.all(stage[owner<0]==97) and np.all((stage>=97)&(stage<=103))
        validation['goods'][good]=dict(frames=501,mask=0,owners_exact=True,customs_unchanged=True,payload_exact_to_v2=sha(run/f'annual_{good}.json.gz')==sha(old/f'annual_{good}.json.gz'));shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz'):assert sha(oldpage/name)==protocol['v2_playback_files'][name]
    shutil.copyfile(oldpage/'map.json.gz',staging/'map.json.gz');original=oldpage/'original_index.html' if (oldpage/'original_index.html').exists() else oldpage/'index.html';assert sha(original)==protocol['v2_playback_files']['index.html'];template=original.read_text(encoding='utf-8');version=validation['result_sha256'][:16]+'-hotH07';validation['cache_version']=version
    html=template.replace(read(old/'candidate_validation.json')['cache_version'],version).replace('咖啡邻接修复v2 · θ20 / J=.18','咖啡已热持续试验 · H=.7 · θ20 / J=.18').replace('本页为邻接修复验证','本页为已热持续试验')
    html=html.replace('</h1>','</h1><p><a href="any_hot_v2/">查看修复v2（H=1对照）</a> · 仅固定宗教亲和&lt;2且月初已经hot的咖啡点正fatigue积累再乘.7；未热/Muslim/其他商品保留原路，本轮未加传统或恢复。</p>',1)
    html=html.replace(" · '+names[good]+", " · '+names[good]+(good==='coffee'?' · 低亲和已hot df+×H.7':' · 其他商品无H分期')+")
    html=retired_links(html,replay)
    (staging/'index.html').write_text(html,encoding='utf-8')
    if args.publish:
        receipt=run_checks(run/'remote_acceptance.json');assert receipt['runtime_hash']==manifest['runtime_hash'] and receipt['required_count']==30 and all(receipt['tests'][name]==sha(ROOT/name) for name in TESTS);assert all(any(n['first20'] is not None and not n['direct_remote_before_hot'] for n in case['new']['neighbors']) for case in comparison['landings'].values());validation['mandatory_acceptance']=receipt;validation['real_landing_contract_passed']=True
    validation.pop('original_scientific_hashes_unchanged',None);validation['preservation_evidence']=preserved
    validation['files']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'};write(staging/'validation.json',validation);write(run/'candidate_validation.json',validation);write(docs/'validation.json',validation);write(docs/'comparison.json',comparison)
    if args.publish:
        for name in ('index.html','validation.json'):
            saved=oldpage/('original_'+name)
            if not saved.exists():shutil.copyfile(oldpage/name,saved)
        text=template.replace('咖啡邻接修复v2','修复v2对照 · H=1')
        for folder in ('any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'):text=text.replace('href="'+folder+'/"','href="../'+folder+'/"')
        text=retired_links(text,replay,'../');text=text.replace('</h1>','</h1><p><a href="../">查看H=.7已热持续试验</a></p>',1);(oldpage/'index.html').write_text(text,encoding='utf-8');v=read(oldpage/'original_validation.json');v['H07_navigation_update']=dict(data_unchanged=True);v['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);write(oldpage/'validation.json',v)
        for folder in ('any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'):
            target=replay/folder
            if (target/'retired.json').exists():continue
            for name in ('index.html','validation.json'):
                saved=target/('before_H07_'+name)
                if not saved.exists():shutil.copyfile(target/name,saved)
            text=(target/'before_H07_index.html').read_text(encoding='utf-8').replace('查看邻接修复v2','查看H=.7已热持续试验').replace('</h1>','</h1><p><a href="../any_hot_v2/">查看修复v2（H=1）</a></p>',1);(target/'index.html').write_text(text,encoding='utf-8');v=read(target/'before_H07_validation.json');v['H07_navigation_update']=dict(data_unchanged=True);v['files']['index.html']=dict(sha256=sha(target/'index.html'),bytes=(target/'index.html').stat().st_size);write(target/'validation.json',v)
        for name in ('map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json','validation.json','index.html'):
            temp=replay/(name+'.new');shutil.copyfile(staging/name,temp);temp.replace(replay/name)
        pointer=dict(kind='published H.7 duration experiment, not accepted working baseline',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmarks_markdown=str((docs/'benchmarks.md').relative_to(ROOT)),benchmarks_json=str((docs/'benchmarks.json').relative_to(ROOT)),benchmark_totals=inventory['totals'],handoff='docs/design/obsession/56_Session_Handoff_20261113.md',standalone_reproduction_run=protocol['candidate_run'],comparison_raw_retired=False,retired_playbacks=[folder for folder in ('any_hot_v1','normalized_continuous','p003_original_fatigue','baseline') if (replay/folder/'retired.json').exists()]);path=docs.parent/'current_published_run.json';temp=path.with_suffix('.json.new');write(temp,pointer);temp.replace(path)
    print(json.dumps(dict(validated=True,published=args.publish,fit=new_fit,cache_version=version),ensure_ascii=False))

if __name__=='__main__':main()
