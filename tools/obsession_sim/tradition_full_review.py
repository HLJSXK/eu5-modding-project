"""Validate and stage one marker-model full trial with explicit old-mechanism references."""
from pathlib import Path
import argparse,base64,gzip,hashlib,json,re,shutil,sys
import numpy as np
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .tradition_full import candidate
from .experiment import code_bundle
from .remote_neighbor_review import write_benchmarks
from .market_cooling050_review import add_checkpoint_relation,contact_summary
from .p003_review import fit,region_summary
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2];DOCS=ROOT/'docs/design/obsession/experiments/market_tradition_J018';REPLAY=DOCS.parent/'epsilon_slowdown/replay';GOODS=('coffee','tea','tobacco')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def date(t):return '未达' if t is None else f'{1337+t//12}-{t%12+1:02d}'
def fronts(folder):
    out={}
    for good in GOODS:
        d=json.loads(gzip.decompress((folder/f'annual_{good}.json.gz').read_bytes()));fractions=[]
        for fr,own in zip(d['frames'],d['owner_frames']):
            owner=np.frombuffer(base64.b64decode(own['values_b64']),dtype='<i4');stage=np.frombuffer(fr['stages'].encode(),dtype='u1');valid=owner>=0;fractions.append(float(((stage>=100)&valid).sum()/valid.sum()) if valid.any() else 0.)
        out[good]=dict(months=[f['month'] for f in d['frames']],fractions=fractions,peak=max(fractions),scope='Annual endpoint owned-location fraction, includes original fixed customs in old mechanism and zero origins in new; not population weighting or same-operator comparison')
    return out

def summarize_cities(run,old,states,meta,receiver):
    loc=np.load(run/'market_sync_monthly.npz');oldloc=np.load(old/'market_sync_monthly.npz');regions=read(run/'market_sync_metadata.json')['regions'];oldregions=read(old/'market_sync_metadata.json')['regions'];inputs=read(run/'inputs.json');out={}
    for city,row in regions.items():
        x=loc[city+'_x'];eligible=loc[city+'_eligible'].astype(bool);hot=(x>=20)&eligible;den=eligible.sum(axis=1);share=np.divide(hot.sum(axis=1),den,out=np.zeros(6000),where=den>0);m=meta['market_names'].index(row['market_id']);mx=states['coffee_x'][:,m];hits=np.flatnonzero(mx>=20)
        nodes=row['nodes']
        first=[v for v in inputs if v['good']=='coffee' and v['node'] in nodes and v['accepted'] and v['actual_delta']>0]
        z=dict(market_id=row['market_id'],peak_hot_share=float(share.max()),peak_month=int(share.argmax()),ever_hot=int(hot.any(axis=0).sum()),market_peak=float(mx.max()),market_first20=int(hits[0]) if len(hits) else None,max_N=int(states['coffee_N'][:,m].max()),first_positive_remote=first[0] if first else None,monthly_hot_share=share.tolist())
        if city in oldregions:
            ox=oldloc[city+'_x'];oe=oldloc[city+'_eligible'].astype(bool);od=oe.sum(axis=1);oshare=np.divide(((ox>=20)&oe).sum(axis=1),od,out=np.zeros(6000),where=od>0);z['old_reference_monthly_hot_share']=oshare.tolist();z['old_peak_hot_share']=float(oshare.max())
        out[city]=z
    return out

def plots(comparison):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,3,figsize=(15,8),layout='constrained')
    for ax,g in zip(axes[0],GOODS):
        for role,color in [('old_reference','#929292'),('candidate','#126d91')]:
            z=comparison['fronts'][role][g];ax.plot(1337+np.array(z['months'])/12,z['fractions'],label=role,color=color)
        ax.set_title(g+' / owned-location annual hot fraction');ax.legend(fontsize=8)
    for ax,city in zip(axes[1],['Lisbon','Madrid','Venice']):
        z=comparison['cities'][city];ax.plot(1337+np.arange(6000)/12,z['monthly_hot_share'],label='new marker model')
        if 'old_reference_monthly_hot_share' in z:ax.plot(1337+np.arange(6000)/12,z['old_reference_monthly_hot_share'],color='#929292',label='old J018 world reference' if comparison.get('world_repair') else 'old spread080 reference')
        ax.set_title(city+' / exact monthly hot coverage');ax.legend(fontsize=8)
    fig.suptitle('World data and R eligibility repair / J=.18 unchanged' if comparison.get('world_repair') else 'One initial J=.18 guess / old mechanism reference, not a J-only causal control');fig.savefig(DOCS/'fronts_and_cities.png',dpi=150);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(15,4),layout='constrained');region=comparison['regions']['tea_5'];axes[0].plot(1337+np.array(region['months'])/12,region['shares']);axes[0].axhline(.5,color='gray',ls='--');axes[0].set_title('Persia tea / actual population-hot share')
    for ax,city in zip(axes[1:],['lisbon','madrid']):
        z=comparison['receiver_detail'][city];t=z['months'];ax.plot(1337+np.array(t)/12,z['center_x'],label='center x');ax.plot(1337+np.array(t)/12,z['max_neighbor_x'],label='max direct-neighbor x');ax.axhline(20,color='gray',ls='--');ax.set_title(city+' / actual monthly x');ax.legend()
    fig.savefig(DOCS/'persia_and_receiver_x.png',dpi=150);plt.close(fig)
    if comparison.get('world_repair'):
        fig,axes=plt.subplots(1,3,figsize=(15,4),layout='constrained')
        for ax,key in zip(axes,['tobacco_0','tobacco_1','tobacco_9']):
            row=comparison['tobacco_population_coverage_annual'][key];ax.plot(1337+np.array(row['months'])/12,row['shares']);ax.axhline(.5,color='gray',ls='--');ax.set_title(key+' / annual population-hot coverage')
        fig.savefig(DOCS/'tobacco_population_coverage.png',dpi=150);plt.close(fig)

def main():
    global DOCS
    ap=argparse.ArgumentParser();ap.add_argument('--publish',action='store_true');ap.add_argument('--experiment',default='market_tradition_J018');args=ap.parse_args();DOCS=ROOT/'docs/design/obsession/experiments'/args.experiment;protocol=read(DOCS/'full_protocol.json');
    reference=ROOT/protocol['comparison_run']
    if not all((reference/f'annual_{g}.json.gz').exists() for g in GOODS):raise ValueError('Historical comparison raw retired. Original tables and reports remain; current own-input maintenance does not need a historical full run.')
    old,cfg=candidate(protocol);run=ROOT/protocol['candidate_run'];m=read(run/'run_started.json');r=read(run/'result.json');done=read(run/'completed.json');prior=read(old/'run_started.json')
    assert done['manifest']==m and done['service_complete'] and done['months']==r['end_month']==6000 and r['fit_only'] and m['config']==cfg and not m.get('integration_check') and not m.get('fixture_only')
    assert m['candidate_protocol_sha256']==sha(DOCS/'full_protocol.json') and m['runtime_hash']==protocol['runtime_hash']==code_bundle()['runtime_hash']
    repair=protocol['version']=='atlantic-merchant-world/1'
    for k in ('graph_hash','profile_sha256','seed','months'):assert m[k]==prior[k]
    if not repair:assert m['world_hash']==prior['world_hash']
    else:assert m['world_hash']==protocol['world_hash'] and m['saved_world_inputs']=={name:row['sha256'] for name,row in protocol['world_input_files'].items()}
    bundle=read(run/'source_bundle.json');assert sha(run/'source_bundle.json')==m['source_bundle_sha256'];raw=run/'observer_raw';raw.mkdir(exist_ok=True);raw_receipt={}
    for name,row in bundle['observer_source'].items():
        source=ROOT/'tools/obsession_sim'/name;assert sha(source)==row['sha256'];dest=raw/name
        if not dest.exists():shutil.copyfile(source,dest)
        assert sha(dest)==row['sha256'];raw_receipt[name]=dict(sha256=sha(dest),file=str(dest.relative_to(ROOT)))
    write(run/'observer_raw_receipt.json',raw_receipt)
    staging=run/'replay';staging.mkdir(exist_ok=True);inventory=write_benchmarks(run,old,DOCS,staging);inventory=add_checkpoint_relation(inventory,DOCS,staging);limits=read(DOCS/'fixed_K_semantics.json');inventory['K_compatibility_limits']=limits;inventory['comparison_kind']='cross-mechanism old spread080 and selected count; not parameter-only causal control'
    for folder in (DOCS,staging):
        write(folder/'benchmarks.json',inventory)
        for name in ('benchmarks.md','benchmarks.html'):
            p=folder/name;text=p.read_text(encoding='utf-8')
            for a,b in [('本轮c=.5','本轮新marker模型'),('正确790b c1父版','旧机制spread080参考'),('790b c1父版','旧机制spread080参考'),('790b c1首次','旧spread080首次'),('790b c1通过/失败/未判','旧spread080原口径')]:text=text.replace(a,b)
            note='K按冻结旧人口均热度及旧case规则原样报告；K1/K7不是marker验收，K4/K5开局custom豁免与offer/accepted边界改变，未判不等于通过。所有人口分母保持，origin未排除。跨机制参考非J-only因果对照。'
            text=text.replace('</h1>','</h1><p>'+note+'</p>',1) if name.endswith('html') else note+'\n\n'+text
            if repair:text=text.replace('旧机制spread080参考','旧J018世界/资格定义参考').replace('旧spread080首次','旧J018首次').replace('旧spread080原口径','旧J018原口径')
            assert note in text
            p.write_text(text,encoding='utf-8')
    state=np.load(run/'market_state_monthly.npz');tradition=np.load(run/'tradition_monthly.npz');meta=read(run/'tradition_metadata.json');receiver=np.load(run/'coffee_receiver_monthly.npz');base=read(run/'inputs/R_base.json')['snapshot'];names=meta['receiver_names'];ids=meta['receiver_nodes'];regions=read(run/'region_monthly.json')
    own_timeline=None
    if repair:
        from .graph import load_json
        from .worlds import Timeline
        world_dir=run/'inputs/registered_world';world_files=read(world_dir/'manifest.json');assert world_files==m['saved_world_inputs']
        for name,digest in world_files.items():assert sha(world_dir/name)==digest
        assert sha(world_dir/'regional_targets.json')==sha(ROOT/'tools/obsession_sim/regional_targets.json')
        priors=read(world_dir/'world_priors.json');own_graph=load_json(run/'inputs/graph/eu5_1337.json');own_timeline=Timeline(own_graph,[base],kind='R',facts=read(world_dir/'world_facts.json')['facts'],seed=m['seed'],faith_groups=read(world_dir/'faith_groups.json'),omit_wc=True,residency_power=priors['foreign_share_quantiles'][priors['r_common_share_quantile']]);assert own_timeline.hash==m['world_hash']
    for good in GOODS:
        flag=tradition[good+'_marker'];assert flag.shape==(6000,len(meta['market_names'])) and np.all(~flag[:-1]|flag[1:])
        first=np.array(meta['first_marker'][good]);actual=np.where(flag.any(axis=0),flag.argmax(axis=0),-1);np.testing.assert_array_equal(first,actual)
        for j in np.flatnonzero(first>0):assert state[good+'_x'][first[j],j]>=20
        for field in ['N','x','f','D','actual_D','I','delta_x']:assert state[good+'_'+field].shape==flag.shape
        for field in ['x','f','D','actual_D','I','delta_x']:assert np.all(np.isfinite(state[good+'_'+field]))
        xx=state[good+'_x'];ff=state[good+'_f'];delta=state[good+'_delta_x'];assert np.all((xx>=0)&(xx<=100)) and np.all((ff>=0)&(ff<=1)) and np.all(np.diff(ff,axis=0)>=0)
        np.testing.assert_array_equal(state[good+'_D'],.0025*state[good+'_N'])
        assert np.all(state[good+'_actual_D']>=-1e-12) and np.all(state[good+'_actual_D']<=state[good+'_D']+1e-12) and np.all(state[good+'_actual_D'][ff>=1]==0)
        z=xx/100.;e0=96*z*z*(1-z);late=29524.5*z**4*(1-z)**8;t=np.clip((z-.2)/.1,0,1);w=t*t*(3-2*t);q=np.minimum(1.,np.maximum(-delta/.5,0)/.01)
        np.testing.assert_array_equal(state[good+'_I'],.16*np.maximum(delta,0)-.5*((1-w)*np.minimum(e0,late)+w*late)*q)

        data=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));olddata=json.loads(gzip.decompress((old/f'annual_{good}.json.gz').read_bytes()));assert data['custom_nodes']==[] and data['masked_nodes']==[] and len(data['frames'])==501
        initial=meta['initial'][good]['initial_origin_nodes'];assert data['initial_origin_nodes']==initial
        for i in range(501):
            if repair:
                state_at,_=own_timeline.at(data['frames'][i]['month']);actual_owners=np.frombuffer(base64.b64decode(data['owner_frames'][i]['values_b64']),dtype='<i4');np.testing.assert_array_equal(actual_owners,state_at.owner)
            else:assert data['owner_frames'][i]==olddata['owner_frames'][i]
            f=np.frombuffer(base64.b64decode(data['fatigue_frames'][i]['values_b64']),dtype='u1');x=np.frombuffer(base64.b64decode(data['x_frames'][i]['values_b64']),dtype='<u2');assert len(f)==len(x)==data['nodes'] and np.all(f[initial]==255) and np.all(x[initial]==0)
        shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    for a in receiver.values():assert a.shape==(6000,len(ids))
    contacts=read(run/'contact_signal_diagnostics.json');assert set(contacts['readers'].values())=={'market_marker'}
    for row in contacts['records']:
        assert row['source_markets'] and len(row['source_markers'])==len(row['source_market_x'])==len(row['source_markets']) and all(row['source_markers']) and row['offered_amount']==28
        for j in row['source_markets']:assert tradition[row['good']+'_marker'][row['month'],j]
        if row['reverse']:assert not row['target_marker']
    inputs=read(run/'inputs.json');firsts={g:next((z for z in inputs if z['good']==g and z['accepted'] and z['actual_delta']>0),None) for g in GOODS};newfit,rows=fit(r);oldfit,_=fit(read(old/'result.json'))
    receiver_detail={}
    from .graph import load_json
    graph=load_json(run/'inputs/graph/eu5_1337.json')
    for city in ['lisbon','madrid']:
        node=graph.names.index(city);j=ids.index(node);neighbors=[ids.index(n) for n in graph.incoming[node] if n in ids];events=[z for z in inputs if z['good']=='coffee' and z['node']==node]
        positive=[z for z in events if z['accepted'] and z['actual_delta']>0];start=positive[0]['month'] if positive else None
        receiver_detail[city]=dict(node=node,first_remote=positive[0] if positive else None,first_attempt=events[0] if events else None,months=list(range(6000)),center_x=receiver['end_x'][:,j].tolist(),max_neighbor_x=receiver['end_x'][:,neighbors].max(axis=1).tolist(),neighbors={names[k]:dict(first20=int(np.flatnonzero(receiver['end_x'][:,k]>=20)[0]) if np.any(receiver['end_x'][:,k]>=20) else None,peak=float(receiver['end_x'][:,k].max()),served_months=int(receiver['served'][:,k].sum()),adj_received_offer=float(receiver['adj_received_offer'][:,k].sum())) for k in neighbors})
    for city,z in receiver_detail.items():
        start=z['first_remote']['month'] if z['first_remote'] else None;center=ids.index(z['node']);neighbors=[ids.index(n) for n in graph.incoming[z['node']] if n in ids]
        z['after_first_positive_input']=None if start is None else {str(lag):dict(month=start+lag,center_x=float(receiver['end_x'][start+lag,center]),center_f=float(receiver['end_f'][start+lag,center]),neighbors={names[j]:dict(x=float(receiver['end_x'][start+lag,j]),f=float(receiver['end_f'][start+lag,j]),served=bool(receiver['served'][start+lag,j]),adj_received_offer=float(receiver['adj_received_offer'][start+lag,j]),market_offer=float(receiver['market_offer'][start+lag,j]),market_receiving_offer=float(receiver['market_receiving_offer'][start+lag,j])) for j in neighbors}) for lag in (0,1,12,60,120,360) if start+lag<6000}
    comparison=dict(fit=newfit,old_reference_fit=oldfit,fronts=dict(candidate=fronts(run),old_reference=fronts(old)),regions=regions,cities=summarize_cities(run,old,state,meta,receiver),receiver_detail=receiver_detail,first_actual_positive_remote=firsts,contacts=contact_summary(run,old),marker_counts={g:dict(opening=int(tradition[g+'_marker'][0].sum()),final=int(tradition[g+'_marker'][-1].sum())) for g in GOODS},K_compatibility=limits,old_reference='Different mechanism spread080, not a J-only control',elapsed_seconds=done['elapsed_seconds'])
    comparison['contacts'].pop('tea_TODO',None);comparison['contacts']['source_semantics']='All goods use persistent market-marker eligibility; tea legacy shared-market exception removed. Raw source x may be zero.'
    for good in GOODS:
        origin_market=np.isin(meta['market_names'],meta['initial'][good]['origin_market_ids']);comparison['marker_counts'][good]['non_origin_new_flags']=int(tradition[good+'_marker'][-1,~origin_market].sum())
    origin_nodes=np.zeros(graph.n,dtype=bool);origin_nodes[meta['initial']['tobacco']['initial_origin_nodes']]=True
    td=json.loads(gzip.decompress((run/'annual_tobacco.json.gz').read_bytes()));owners0=np.frombuffer(base64.b64decode(td['owner_frames'][0]['values_b64']),dtype='<i4');owners_last=np.frombuffer(base64.b64decode(td['owner_frames'][-1]['values_b64']),dtype='<i4')
    comparison['tobacco_startup']=dict(origin_flags=int(np.isin(meta['market_names'],meta['initial']['tobacco']['origin_market_ids']).sum()),non_origin_new_flags=comparison['marker_counts']['tobacco']['non_origin_new_flags'],market_x_peak=float(state['tobacco_x'].max()),market_N_peak=int(state['tobacco_N'].max()),positive_injection_count=sum(z['good']=='tobacco' and z['accepted'] and z['actual_delta']>0 for z in inputs),injection_attempts=sum(z['good']=='tobacco' for z in inputs),first_actual_positive_remote=firsts['tobacco'],all_graph_nodes=graph.n,initial_origin_nodes=int(origin_nodes.sum()),non_origin_nodes=int((~origin_nodes).sum()),owned_non_origin_frame0=int(((owners0>=0)&~origin_nodes).sum()),owned_non_origin_final=int(((owners_last>=0)&~origin_nodes).sum()),scope='Origin flags are opening sources, not diffusion achievements. Actual injection records/monthly market arrays, distinct from read-only structural prescan; no full monthly global node trace was archived.')
    if repair:
        from .merchant_world_analysis import enrich
        enrich(comparison,run,old,meta,graph,own_timeline)
    write(DOCS/'comparison.json',comparison);plots(comparison)
    for image in ('fronts_and_cities.png','persia_and_receiver_x.png')+ (('tobacco_population_coverage.png',) if repair else ()):shutil.copyfile(DOCS/image,staging/image)
    hover=dict(node_market_index=[(meta['market_names'].index(base['locations'][n]['market']) if base['locations'][n].get('market') in meta['market_names'] else -1) for n in graph.names],market_names=meta['market_names'],first_marker=meta['first_marker'],origin_ids={g:meta['initial'][g]['origin_market_ids'] for g in GOODS},semantics='R market memberships are static in this saved world; marker presence at viewed month follows first activation, independent of heat')
    write(staging/'marker_hover.json',hover)
    reference_folder='J018_reference' if repair else 'spread080';reference_label='旧J018世界/资格定义参考' if repair else '旧机制spread080参考'
    version=sha(run/'result.json')[:16]+('-merchant-world' if repair else '-marker-J018');template=(REPLAY/'index.html').read_text(encoding='utf-8');oldversion=read(REPLAY/'validation.json')['cache_version'];assert read(DOCS.parent/'current_published_run.json')['result_sha256']==protocol['parent_result_sha256']
    html=template.replace(oldversion,version).replace('<span class="key"><i class="chip custom"></i>固定开局习俗</span>','').replace('owner和固定习俗状态','owner和市场来源标记');html=re.sub(r'<title>.*?</title>','<title>商人资料与资格修复（参数保持）</title>' if repair else '<title>市场标记模型初始J=.18试验</title>',html,count=1)
    header='<header><h1>市场标记模型：初始J=.18单轮试验</h1><p><a href="spread080/">旧机制spread080参考</a> · <a href="cooling050/">旧cooling050</a> · <a href="count_checkpoint/">用户最佳count</a> · <a href="benchmarks.html">完整35＋8＋7表</a> · <a href="fronts_and_cities.png">前沿/覆盖图</a> · <a href="persia_and_receiver_x.png">波斯与邻接图</a></p><p>三商品any-hot、持久市场来源标记、通用满疲劳拒收；origin只开局x0/f1。旧机制对照不是仅J不同的因果控制。图中显示真实x/f，无色origin仍可有来源标记。</p><p id="parameters"></p><p id="status">载入…</p><p id="precision"></p></header>'
    if repair:header=header.replace('市场标记模型：初始J=.18单轮试验','商人世界资料与资格定义修正：J=.18不变').replace('href="spread080/"','href="J018_reference/"').replace('旧机制spread080参考',reference_label).replace('旧机制对照不是仅J不同的因果控制','仅比较世界资料与R资格定义修正，参数/满疲劳规则保持')
    html=re.sub(r'<header>.*?</header>',lambda _:header,html,count=1,flags=re.S);html=html.replace('let ownerValues=null;', 'let markerHover=null;let ownerValues=null;') if 'let markerHover=' not in html else html;html=html.replace("(async()=>{shared=await fetchData('map');", "(async()=>{markerHover=await (await fetch('marker_hover.json?v="+version+"')).json();shared=await fetchData('map');")
    html=re.sub(r"\$\('parameters'\)\.textContent=.*?;", "$('parameters').textContent='J=.18 · 3good any-hot · marker source · full-fatigue receiving gate · source raw heat is not eligibility';",html,count=1)
    html=re.sub(r"\$\('precision'\)\.textContent=.*?;", "$('precision').textContent='真实有效x/f与owner年度端点；悬浮可核市场来源标记。K表保持冻结旧口径，不作为marker验收。';",html,count=1)
    if 'markerHover.node_market_index[v]' not in html:
        html=html.replace("$('info').textContent=text;", "if(markerHover){const m=markerHover.node_market_index[v];if(m<0){text+=' · 无市场：来源标记不适用';}else{const t=markerHover.first_marker[loadedGood][m],active=t>=0&&data.frames[index].month>=t;text+=' · market '+markerHover.market_names[m]+' · 来源标记 '+(active?'有':'无')+' · 首次 '+(t<0?'未触发':date(t));}}$('info').textContent=text;")
    (staging/'index.html').write_text(html,encoding='utf-8');map_data=json.loads(gzip.decompress((REPLAY/'map.json.gz').read_bytes()));geometry_hash=canonical_hash(map_data['geometry']);map_data['customs']={g:dict(nodes=[],values={}) for g in GOODS};map_data['origin_market_ids']={g:meta['initial'][g]['origin_market_ids'] for g in GOODS};map_data['origin_initialization_only']=True;map_data['world_hash']=m['world_hash'];map_data['runtime_hash']=m['runtime_hash'];
    if repair:map_data['country_names']=own_timeline.country_names
    map_data['marker_metadata_file']='marker_hover.json';assert canonical_hash(map_data['geometry'])==geometry_hash;(staging/'map.json.gz').write_bytes(gzip.compress(json.dumps(map_data,separators=(',',':')).encode(),mtime=0))
    validation=dict(run=protocol['candidate_run'],runtime_hash=m['runtime_hash'],result_sha256=sha(run/'result.json'),source_bundle_sha256=m['source_bundle_sha256'],cache_version=version,months=6000,fit_only=True,frames=501,owners_same_world=not repair,owners_checked_against_own_saved_timeline=repair,initial_origin_x0f1_observed=True,markers_latched_and_first_activation_checked=True,all_contact_sources_marked=True,observer_raw=raw_receipt,K_compatibility=limits,preflight=read(DOCS/'preflight_validation.json'),files={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'})
    write(DOCS/'full_validation.json',validation);write(staging/'validation.json',validation);write(run/'candidate_validation.json',validation)
    if args.publish:
        backup=run/'previous_published_backup';backup.mkdir(exist_ok=False);names_to_copy=list(validation['files'])+['validation.json']
        for p in REPLAY.iterdir():
            if p.is_file():shutil.copyfile(p,backup/p.name)
        shutil.copyfile(DOCS.parent/'current_published_run.json',backup/'current_published_run.json')
        oldpage=REPLAY/reference_folder;oldpage.mkdir()
        for p in backup.iterdir():
            if p.name!='current_published_run.json':shutil.copyfile(p,oldpage/p.name)
        text=(oldpage/'index.html').read_text(encoding='utf-8');text=re.sub(r'<h1>.*?</h1>','<h1>'+reference_label+'</h1>',text,count=1);text=text.replace('href="spread080/"','href="../spread080/"').replace('href="cooling050/"','href="../cooling050/"').replace('href="count_checkpoint/"','href="../count_checkpoint/"').replace('</h1>','</h1><p><a href="../">当前市场标记模型</a></p>',1);text=re.sub(r"\$\('parameters'\)\.textContent=.*?;",("$('parameters').textContent='旧J018世界/资格定义参考 · J=.18与marker/full-fatigue规则保持；当时世界2cd48/runtime683';" if repair else "$('parameters').textContent='旧spread080机制参考 · coffee J=.144 · tea/tobacco连续邻接p=.0024 · 无持久市场来源标记';"),text,count=1);(oldpage/'index.html').write_text(text,encoding='utf-8');ov=read(oldpage/'validation.json');ov['navigation_only']=True;ov['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);write(oldpage/'validation.json',ov)
        for folder in ('cooling050','count_checkpoint'):
            page=REPLAY/folder
            for name in ('index.html','validation.json'):shutil.copyfile(page/name,backup/(folder+'_'+name))
            text=(page/'index.html').read_text(encoding='utf-8').replace('当前传播减速×.8试验','当前市场标记模型J=.18').replace('当前传播减速试验','当前市场标记模型J=.18')
            (page/'index.html').write_text(text,encoding='utf-8');pv=read(page/'validation.json');pv['marker_J018_navigation_only']=True;pv['files']['index.html']=dict(sha256=sha(page/'index.html'),bytes=(page/'index.html').stat().st_size);write(page/'validation.json',pv)
        for name in names_to_copy:
            target=REPLAY/(name+'.new');shutil.copyfile(staging/name,target);target.replace(REPLAY/name)
        write(DOCS.parent/'current_published_run.json',dict(kind=('merchant world data and R eligibility repair; parameters unchanged; not adopted user best' if repair else 'single initial-guess marker-model experiment; not adopted user best'),**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmark_totals=inventory['totals'],comparison_animation_url='http://127.0.0.1:8778/'+reference_folder+'/',checkpoint_animation_url='http://127.0.0.1:8778/count_checkpoint/'))
    print(json.dumps(dict(validated=True,published=args.publish,fit=newfit,version=version),ensure_ascii=False))
if __name__=='__main__':main()
