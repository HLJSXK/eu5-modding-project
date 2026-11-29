"""Validate, compare and stage the single five-channel slowdown trial."""
from pathlib import Path
from collections import Counter
import argparse,base64,gzip,hashlib,json,re,shutil,sys
import numpy as np
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .experiment import code_bundle
from .market_count_probe import candidate
from .remote_neighbor_review import write_benchmarks
from .p003_review import fit,source_summary,region_summary
from .market_cooling050_review import diagnostic_summary,contact_summary,add_checkpoint_relation
from .market_cooling050_analysis import synchronization,response_comparison,cooling_onset
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]
DOCS=ROOT/'docs/design/obsession/experiments/spread_slowdown080'
REPLAY=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
GOODS=('coffee','tea','tobacco')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def date(t):return '未达' if t is None else f'{1337+t//12}-{t%12+1:02d}'
def front(folder):
    out={}
    for good in GOODS:
        data=json.loads(gzip.decompress((folder/f'annual_{good}.json.gz').read_bytes()))
        fractions=[];ever=np.zeros(data['nodes'],dtype=bool);ever_eligible=np.zeros(data['nodes'],dtype=bool);first=np.full(data['nodes'],-1)
        for frame,owners in zip(data['frames'],data['owner_frames']):
            stage=np.frombuffer(frame['stages'].encode(),dtype=np.uint8);owner=np.frombuffer(base64.b64decode(owners['values_b64']),dtype='<i4')
            valid=owner>=0;valid[np.asarray(data['custom_nodes'],dtype=int)]=False
            assert np.all((stage>=ord('a'))&(stage<=ord('g'))), 'This excitable-only endpoint front requires stages a..g'
            ever_eligible|=valid
            hot=(stage>=ord('d'))&valid;new=hot&~ever;first[new]=frame['month'];ever|=hot
            fractions.append(float(hot.sum()/valid.sum()) if valid.any() else 0.)
        out[good]=dict(first20_by_node=first.tolist(),ever_eligible_by_node=ever_eligible.tolist(),months=[f['month'] for f in data['frames']],hot_location_fraction=fractions,peak_fraction=max(fractions),peak_month=data['frames'][int(np.argmax(fractions))]['month'],ever_hot_locations=int(ever.sum()),annual_first20_quantiles=np.quantile(first[first>=0],[.1,.5,.9]).tolist() if ever.any() else None,precision='Annual endpoint engine stages, owned noncustom locations; unweighted global spatial coverage, no between-frame inference')
    return out

def figures(run,old,summary,fronts):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,3,figsize=(14,8),layout='constrained')
    for j,good in enumerate(GOODS):
        for role,color in [('previous','#929292'),('candidate','#16739a')]:
            row=fronts[role][good];axes[0,j].plot(1337+np.array(row['months'])/12,row['hot_location_fraction'],label=role,color=color)
        axes[0,j].set_title(good+' / global owned noncustom hot locations');axes[0,j].legend()
    for ax,(city,row) in zip(axes[1],summary['regions'].items()):
        pair=row['monthly_pair'];years=1337+np.arange(6000)/12
        ax.plot(years,pair['late_hot_fraction'],color='#929292',label='cooling050 parent')
        ax.plot(years,pair['candidate_hot_fraction'],color='#16739a',label='spread080 candidate');ax.set_title(city+' / actual monthly hot coverage');ax.legend()
    fig.suptitle('Five propagation channels x0.8; same natural cooling, fatigue and negative output rules')
    fig.savefig(DOCS/'front_and_city_coverage.png',dpi=150);plt.close(fig)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--publish',action='store_true');args=parser.parse_args()
    protocol=read(DOCS/'full_protocol.json');assert protocol['parent_run']==protocol['comparison_run'];old,cfg=candidate(protocol);run=ROOT/protocol['candidate_run']
    m=read(run/'run_started.json');prior=read(old/'run_started.json');r=read(run/'result.json');previous=read(old/'result.json');done=read(run/'completed.json')
    assert m['config']==cfg and done['manifest']==m and done['service_complete'] and done['months']==r['end_month']==6000 and r['fit_only']
    assert m['runtime_hash']==protocol['runtime_hash']==code_bundle()['runtime_hash']
    assert m['candidate_protocol_sha256']==sha(DOCS/'full_protocol.json') and sha(run/'source_bundle.json')==m['source_bundle_sha256']
    for key in ('world_hash','graph_hash','profile_sha256','seed','months'):assert m[key]==prior[key]
    assert sha(old/'source_bundle.json')==prior['source_bundle_sha256']
    parent_bundle=read(old/'source_bundle.json');assert parent_bundle['runtime_hash']==prior['runtime_hash']==m['runtime_hash']
    assert {k:v['sha256'] for k,v in parent_bundle['files'].items()}=={k:v['sha256'] for k,v in code_bundle()['files'].items()}
    bundle=read(run/'source_bundle.json');assert bundle['observer_source']['epsilon_experiment.py']['sha256']==protocol['observer_sha256']
    assert sha(ROOT/'tools/obsession_sim/epsilon_experiment.py')==protocol['observer_sha256']
    raw_receipt=read(run/'observer_raw_receipt.json')
    for name,row in raw_receipt['files'].items():assert sha(ROOT/row['raw_sidecar'])==row['raw_sha256']==bundle['observer_source'][name]['sha256']
    for rel,files in read(DOCS/'retained_before.json').items():
        for name,row in files.items():assert sha(ROOT/rel/name)==row['sha256']
    staging=run/'replay';staging.mkdir(exist_ok=True)
    inventory=write_benchmarks(run,old,DOCS,staging);inventory=add_checkpoint_relation(inventory,DOCS,staging)
    assert len(inventory['formal'])+len(inventory['other_targets'])==35 and len(inventory['negative_constraints'])==8 and len(inventory['conditional_benchmarks'])==7
    # Shared table writer has historical column captions; adapt only this new delivery.
    for folder in (DOCS,staging):
        for name in ('benchmarks.md','benchmarks.html'):
            path=folder/name;s=path.read_text(encoding='utf-8')
            for a,b in [('本轮c=.5','本轮传播×.8'),('正确790b c1父版','直接cooling050父版'),('790b c1父版','直接cooling050父版'),('790b c1首次','直接cooling050父首次'),('790b c1通过/失败/未判','直接cooling050父通过/失败/未判')]:s=s.replace(a,b)
            path.write_text(s,encoding='utf-8')
    goods={}
    for good in GOODS:
        data=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));before=json.loads(gzip.decompress((old/f'annual_{good}.json.gz').read_bytes()))
        assert data['masked_nodes']==[] and data['nodes']==before['nodes'] and data['custom_nodes']==before['custom_nodes'] and data['custom_values']==before['custom_values']
        for key in ('frames','x_frames','fatigue_frames','owner_frames'):assert len(data[key])==501
        custom=np.array(data['custom_nodes'],dtype=int)
        for i in range(501):
            assert data['frames'][i]['month']==before['frames'][i]['month']
            assert data['owner_frames'][i]==before['owner_frames'][i]
            x=np.frombuffer(base64.b64decode(data['x_frames'][i]['values_b64']),dtype='<u2');ox=np.frombuffer(base64.b64decode(before['x_frames'][i]['values_b64']),dtype='<u2');owner=np.frombuffer(base64.b64decode(data['owner_frames'][i]['values_b64']),dtype='<i4')
            stage=np.frombuffer(data['frames'][i]['stages'].encode(),dtype=np.uint8);f=np.frombuffer(base64.b64decode(data['fatigue_frames'][i]['values_b64']),dtype=np.uint8)
            assert len(x)==len(f)==len(stage)==data['nodes'] and np.all(x[owner<0]==0) and np.all(stage[owner<0]==97) and np.array_equal(x[custom],ox[custom])
        shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz');goods[good]=dict(frames=501,owners_exact=True,customs_exact=True,unmasked=True)
    before_fit,before_rows=fit(previous);after_fit,after_rows=fit(r);by={v['id']:v for v in before_rows};pairs=[]
    targets={v['id']:v for v in read(ROOT/'tools/obsession_sim/regional_targets.json')['targets']}
    for row in after_rows:
        a=by[row['id']]['simulated_month'];b=row['simulated_month'];target=targets[row['id']];err=row['error_months'];tol=target['tolerance_months']
        pairs.append(dict(id=row['id'],good=row['good'],old_month=a,new_month=b,shift_months=None if a is None or b is None else b-a,new_error_months=err,status='unreached' if b is None else 'early' if err < -tol else 'late' if err>tol else 'within_tolerance'))
    states=np.load(run/'market_state_monthly.npz');market_meta=read(run/'market_state_metadata.json');assert sha(run/'market_state_monthly.npz')==market_meta['npz_sha256']
    for good in GOODS:
        x=states[good+'_x'];f=states[good+'_f'];d=states[good+'_delta_x'];z=x/100.;q=np.minimum(1.,np.maximum(-d/.5,0.)/.01);e0=96*z*z*(1-z);late=29524.5*z**4*(1-z)**8;t=np.clip((z-.2)/.1,0,1);w=t*t*(3-2*t)
        np.testing.assert_array_equal(states[good+'_D'],.0025*states[good+'_N'])
        np.testing.assert_array_equal(states[good+'_I'],.16*np.maximum(d,0)-.5*((1-w)*np.minimum(e0,late)+w*late)*q)
        assert x.shape==f.shape==(6000,len(market_meta['market_names'])) and np.all(np.isfinite(x)) and np.all((x>=0)&(x<=100)) and np.all(np.diff(f,axis=0)>=0)
    sync=synchronization(run,old);fronts={role:front(folder) for role,folder in [('previous',old),('candidate',run)]}
    paired_front={}
    for good in GOODS:
        a=np.array(fronts['previous'][good].pop('first20_by_node'));b=np.array(fronts['candidate'][good].pop('first20_by_node'));common=(a>=0)&(b>=0);shift=b[common]-a[common]
        eligible=np.array(fronts['previous'][good].pop('ever_eligible_by_node'))&np.array(fronts['candidate'][good].pop('ever_eligible_by_node'))
        paired_front[good]=dict(ever_eligible_intersection=int(eligible.sum()),excluded_nodes=int((~eligible).sum()),common_reached=int(common.sum()),delayed=int((shift>0).sum()),advanced=int((shift<0).sum()),unchanged=int((shift==0).sum()),median_shift_months=float(np.median(shift)) if len(shift) else None,lost_reach=int(((a>=0)&(b<0)).sum()),new_reach=int(((a<0)&(b>=0)).sum()),both_unreached=int(((a<0)&(b<0)&eligible).sum()),precision='Same-node annual first20 endpoint observations; missing excluded from shift denominator, never treated as infinite delay')
    response=response_comparison(run,old);response['scope']='Actual monthly full-world N/x/f; direct cooling050 parent; only five registered propagation parameters differ. Same T=.06, low x6, c=.5, fatigue and negative-output rules. Count anchors may follow heating; missing/negative lags/censoring retained. Not a fixed-N causal counterfactual.';contacts=contact_summary(run,old)
    # Independently align old/new city retirement at each run's own first negative month.
    retirement={}
    for role,folder in [('previous',old),('candidate',run)]:
        states=np.load(folder/'market_state_monthly.npz');loc=np.load(folder/'market_sync_monthly.npz');meta=read(folder/'market_sync_metadata.json');sm=read(folder/'market_state_metadata.json');retirement[role]={}
        for city,row in meta['regions'].items():
            j=sm['market_names'].index(row['market_id']);hits=np.flatnonzero(states['coffee_I'][:,j]<0);onset=int(hits[0]) if len(hits) else None
            episode=(sync['regions'][city].get('negative_onset_after_market_peak') if role=='candidate' else sync['regions'][city]['monthly_pair']['late_episode'].get('negative_onset_after_market_peak'))
            retirement[role][city]=dict(primary_after_first_M20_episode_peak=episode,first_negative_any_diagnostic=cooling_onset(loc[city+'_x'],loc[city+'_f'],loc[city+'_eligible'].astype(bool),onset),scope='Primary retirement starts at first negative after each run own first M20 episode market peak. First-negative-any may be low-state noise and is diagnostic only.')
    comparison=dict(parent_fit=before_fit,candidate_fit=after_fit,timing_pairs=pairs,timing_changes=dict(Counter('missing' if v['shift_months'] is None else 'delayed' if v['shift_months']>0 else 'advanced' if v['shift_months']<0 else 'unchanged' for v in pairs)),candidate_timing_status=dict(Counter(v['status'] for v in pairs)),paired_front=paired_front,fronts=fronts,regions={role:region_summary(folder) for role,folder in [('previous',old),('candidate',run)]},source={role:source_summary(folder) for role,folder in [('previous',old),('candidate',run)]},contacts=contacts,retirement=retirement,performance=dict(previous_seconds=read(old/'completed.json')['elapsed_seconds'],candidate_seconds=done['elapsed_seconds'],previous_U=previous['total_U'],candidate_U=r['total_U']),positive_negative_services={role:diagnostic_summary(folder) for role,folder in [('previous',old),('candidate',run)]})
    for name,value in [('comparison',comparison),('synchronization',sync),('market_response',response)]:write(DOCS/(name+'.json'),value)
    finite_shifts=[v['shift_months'] for v in pairs if v['shift_months'] is not None]
    comparison['paired_target_shift']=dict(common_reached=len(finite_shifts),median_shift_months=float(np.median(finite_shifts)) if finite_shifts else None,lost_reach=[v['id'] for v in pairs if v['old_month'] is not None and v['new_month'] is None],new_reach=[v['id'] for v in pairs if v['old_month'] is None and v['new_month'] is not None],both_unreached=[v['id'] for v in pairs if v['old_month'] is None and v['new_month'] is None])
    write(DOCS/'comparison.json',comparison)
    figures(run,old,sync,fronts)
    version=sha(run/'result.json')[:16]+'-spread080';template=(REPLAY/'index.html').read_text(encoding='utf-8');oldversion=read(REPLAY/'validation.json')['cache_version']
    assert read(REPLAY.parent.parent/'current_published_run.json')['result_sha256']==protocol['parent_result_sha256']
    for good in GOODS:assert sha(REPLAY/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
    page=template.replace(oldversion,version)
    page=re.sub(r'<title>.*?</title>','<title>传播五渠道统一减速20%试验</title>',page,count=1)
    header='<header><h1>传播五渠道统一减速20%试验</h1><p><a href="cooling050/">直接父版 cooling050</a> · <a href="count_checkpoint/">用户最佳 count</a> · <a href="benchmarks.html">完整35＋8＋7表</a></p><p>邻接p、咖啡J、商人与所有权hazard、市场正相位gain各×.8。source/events、+28、自然冷却c=.5、阈6、疲劳与负输出规则保留。</p><p>6000月R/S/seed0 fit-only；最新实验展示，不自动成为用户最佳。</p><p id="parameters">five propagation channels ×0.8</p><p id="status" role="status">正在载入…</p><p id="precision"></p></header>'
    page=re.sub(r'<header>.*?</header>',lambda _:header,page,count=1,flags=re.S);(staging/'index.html').write_text(page,encoding='utf-8');shutil.copyfile(REPLAY/'map.json.gz',staging/'map.json.gz')
    validation=dict(mode='single registered five-channel x.8 propagation slowdown',runtime_hash=m['runtime_hash'],result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],cache_version=version,months=6000,fit_only=True,goods=goods,tests=read(DOCS/'preflight_validation.json'),retained_82_files_unchanged=True,causal_boundary='Identical-state propagation knobs reduced; actual N/x/f/negative outputs can change through feedback. Successful contacts are not total attempts; annual global fronts are endpoint observations.',files={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'})
    write(DOCS/'full_validation.json',validation);write(staging/'validation.json',validation);write(run/'candidate_validation.json',validation)
    if args.publish:
        backup=run/'parent_playback_backup';backup.mkdir(exist_ok=False)
        names=('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json')
        for name in names:shutil.copyfile(REPLAY/name,backup/name)
        parentpage=REPLAY/'cooling050';shutil.copytree(backup,parentpage)
        pp=(parentpage/'index.html').read_text(encoding='utf-8');pp=re.sub(r'<h1>.*?</h1>','<h1>直接对照：cooling050自然冷却版</h1>',pp,count=1);pp=pp.replace('href="count_checkpoint/"','href="../count_checkpoint/"');pp=pp.replace('</h1>','</h1><p><a href="../">当前传播减速试验</a></p>',1);(parentpage/'index.html').write_text(pp,encoding='utf-8')
        pv=read(parentpage/'validation.json');pv['navigation_update_only']=True;pv['files']['index.html']=dict(sha256=sha(parentpage/'index.html'),bytes=(parentpage/'index.html').stat().st_size);write(parentpage/'validation.json',pv)
        bestpage=REPLAY/'count_checkpoint'
        for name in ('index.html','validation.json'):shutil.copyfile(bestpage/name,backup/('best_navigation_original_'+name))
        bp=(bestpage/'index.html').read_text(encoding='utf-8').replace('保留版本对照：最新自然冷却c=.5','当前传播减速×.8试验')
        (bestpage/'index.html').write_text(bp,encoding='utf-8');bv=read(bestpage/'validation.json');bv['spread080_navigation_only']=True;bv['files']['index.html']=dict(sha256=sha(bestpage/'index.html'),bytes=(bestpage/'index.html').stat().st_size);write(bestpage/'validation.json',bv)
        for name in names:
            temp=REPLAY/(name+'.new');shutil.copyfile(staging/name,temp);temp.replace(REPLAY/name)
        pointer=REPLAY.parent.parent/'current_published_run.json';shutil.copyfile(pointer,backup/'current_published_run.json')
        write(pointer,dict(kind='latest published slowdown experiment; user best remains count7bee',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,comparison_animation_url='http://127.0.0.1:8778/cooling050/',checkpoint_animation_url='http://127.0.0.1:8778/count_checkpoint/',benchmark_totals=inventory['totals'],standalone_reproduction_run=protocol['candidate_run']))
        archive=DOCS/'previous_working';archive.mkdir()
        for name in ('current_working_baseline.json','current_working_config.json'):shutil.copyfile(DOCS.parent/name,archive/name)
        write(DOCS.parent/'current_working_config.json',cfg)
        baseline=read(archive/'current_working_baseline.json');baseline.update(version='2026-11-15-spread080',status='Latest completed slowdown experiment; selected best count7bee unchanged',run=protocol['candidate_run'],config_canonical_hash=canonical_hash(cfg),config_sha256=sha(DOCS.parent/'current_working_config.json'),source_bundle_sha256=m['source_bundle_sha256'],result_sha256=sha(run/'result.json'),previous_working_baseline='spread_slowdown080/previous_working/current_working_baseline.json');write(DOCS.parent/'current_working_baseline.json',baseline)
    print(json.dumps(dict(validated=True,published=args.publish,fit=after_fit,timing=comparison['timing_changes'],version=version),ensure_ascii=False))
if __name__=='__main__':main()
