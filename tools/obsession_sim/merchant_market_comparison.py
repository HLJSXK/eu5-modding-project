"""Read-only three-arm actual-market coverage comparison for merchant activation."""
from pathlib import Path
import argparse,base64,gzip,hashlib,json,sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .graph import load_json
ROOT=Path(__file__).resolve().parents[2]
DOCS=ROOT/'docs/design/obsession/experiments/merchant_market_activation_20261117'
BASES={'reference2':ROOT/'tmp/land080_full_20261117','ownership_off':ROOT/'tmp/ref2_ownoff_20261117'}
CASES=[('coffee','London',381),('coffee','Lisbon',2708),('coffee','Venice',18378)]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def first(mask):
    a=np.flatnonzero(mask);return int(a[0]) if len(a) else None

def annual_coverage(folder,out):
    graph=load_json(folder/'inputs/graph/eu5_1337.json');base=read(folder/'inputs/R_base.json');base=base.get('snapshot',base);meta=read(folder/'market_state_metadata.json');names=meta['market_names'];index={n:i for i,n in enumerate(names)};n=len(names);market=np.array([index.get(base['locations'][name].get('market'),-1) for name in graph.names]);pop=np.array([base['locations'][name]['population'] for name in graph.names]);arrays={};months=None
    # This registered R world has one snapshot; its facts change owner/religion/
    # capital/residency, never market or population (world hash is separately bound).
    facts=read(folder/'inputs/registered_world/world_facts.json')['facts'];assert not any(f.get('kind') in ['population','market','market_region'] for f in facts)
    for good in ['coffee','tea','tobacco']:
        data=json.loads(gzip.decompress((folder/f'annual_{good}.json.gz').read_bytes()));assert data['masked_nodes']==[];months=np.array([x['month'] for x in data['frames']],dtype=np.int32);rows={k:np.empty((len(months),n)) for k in ['eligible_nodes','positive_nodes','hot_nodes','eligible_population','hot_population']};zones=np.zeros(graph.n,dtype=bool);zones[data['custom_nodes']]=True
        for i,(stage,own) in enumerate(zip(data['frames'],data['owner_frames'])):
            owner=np.frombuffer(base64.b64decode(own['values_b64']),dtype='<i4');eligible=(market>=0)&(owner>=0)&~zones;codes=(np.frombuffer(stage['stages'].encode('ascii'),dtype=np.uint8)-97)%7;hot=eligible&(codes>=3);positive=eligible&(codes>0)
            for key,mask,weights in [('eligible_nodes',eligible,None),('positive_nodes',positive,None),('hot_nodes',hot,None),('eligible_population',eligible,pop[eligible]),('hot_population',hot,pop[hot])]:rows[key][i]=np.bincount(market[mask],weights=weights,minlength=n)
        for key,value in rows.items():arrays[good+'_'+key]=value
    np.savez_compressed(out,months=months,**arrays)
    return dict(market_names=names,precision='Actual unmasked annual stage classification and contemporaneous owner; fixed R market/population verified from single snapshot/fact schema. Not a monthly first-arrival claim.',world_hash=read(folder/'run_started.json')['world_hash'],array_sha256=sha(out),run=str(folder.relative_to(ROOT)))

def prepare_baselines():
    result={}
    for label,folder in BASES.items():
        arrays=DOCS/(label+'_annual_market_coverage.npz');result[label]=annual_coverage(folder,arrays);state=np.load(folder/'market_state_monthly.npz');trad=read(folder/'tradition_metadata.json');signals=read(folder/'contact_signal_diagnostics.json')['records'];sync=read(folder/'market_sync_metadata.json');values=np.load(folder/'market_sync_monthly.npz');base=read(folder/'inputs/R_base.json');base=base.get('snapshot',base);cases=[]
        for good,name,node in CASES:
            records=[x for x in signals if x['good']==good and x['target_node']==node];assert records;event=records[0];m=event['target_market'];row=sync['regions'][name];assert row['market_id']==trad['market_names'][m];assert not row['membership_changes'];assert np.all(values[name+'_market']==m);eligible=values[name+'_eligible'].astype(bool);assert np.array_equal(eligible,values[name+'_owner']>=0);weights=np.array([base['locations'][n]['population'] for n in row['names']]);den=eligible@weights;hotpop=((values[name+'_x']>=20)&eligible)@weights;share=np.divide(hotpop,den,out=np.zeros_like(hotpop),where=den>0);x=state[good+'_x'][:,m];N=state[good+'_N'][:,m];cases.append(dict(good=good,name=name,node=node,market=m,market_name=trad['market_names'][m],anchor_node_first_successful_contact=event['month'],market_first_successful_contact=min((e['month'] for e in signals if e['good']==good and e['target_market']==m),default=None),first_location_positive=next((e['month'] for e in records if e['accepted'] and e['actual_delta']>0),None),first_market20=first(x>=20),first_marker=trad['first_marker'][good][m],first_population_half20=first((den>0)&(hotpop>=.5*den)),peak_population_share=float(share.max()),months_population_atleast_half=int(np.count_nonzero((den>0)&(hotpop>=.5*den))),market_peak=float(x.max()),N_peak=int(N.max()),market_f_at_first_contact=float(state[good+'_f'][event['month'],m]),coverage_precision='Exact monthly actual eligible roster: all membership changes empty, all roster market/owner eligibility recorded; includes all f1/cold eligible population'))
        result[label]['cases']=cases
    write(DOCS/'baseline_market_comparison.json',result);print('Two baseline annual all-market coverages and3 exact monthly coffee markets prepared');return result

def longest(mask):
    best=run=0
    for x in mask:run=run+1 if x else 0;best=max(best,run)
    return best

def compare(full):
    baseline=read(DOCS/'baseline_market_comparison.json');obs=read(full/'merchant_market_metadata.json');arrays=np.load(full/'merchant_market_monthly.npz');signals=read(full/'contact_signal_diagnostics.json')['records'];ledgers=json.loads(gzip.decompress((full/'merchant_market_ledger.json.gz').read_bytes()));summaries={};cases=[]
    for good in ['coffee','tea','tobacco']:
        rows=ledgers[good];queue=[x for x in rows if x['type']=='merchant_market_queue'];consume=[x for x in rows if x['type']=='merchant_market_consume'];absorbed=[x for x in consume if x['actual_delta']>0];summaries[good]=dict(successful_contact_queue_calls=len(queue),consumed_market_batches=len(consume),absorbed_market_batches=len(absorbed),fatigue_rejections=sum(x.get('status')=='market_full_fatigue' for x in consume),actual_received_location_services=sum(x.get('received_services',0) for x in absorbed),actual_received_component_sum=sum(x.get('receiver_accepted_component_sum',0.) for x in absorbed),full_fatigue_location_service_blocks=sum(x.get('receiver_full_fatigue_blocks',0) for x in absorbed),actual_wake_members=sum(x.get('wake_members',0) for x in absorbed),new_queue_entries=sum(x.get('new_queue_entries',0) for x in absorbed))
    for good,name,node in CASES:
        old=next(c for c in baseline['ownership_off']['cases'] if c['good']==good and c['name']==name);m=obs['market_names'].index(old['market_name']);eligible=arrays[good+'_eligible_population'][:,m];hot=arrays[good+'_hot_population'][:,m];mask=(eligible>0)&(hot>=.5*eligible);share=np.divide(hot,eligible,out=np.zeros_like(hot),where=eligible>0);events=[e for e in signals if e['good']==good and e['target_node']==node];delivered=[e for e in ledgers[good] if e['type']=='merchant_market_consume' and e['market']==m and e['actual_delta']>0];item=dict(good=good,name=name,node=node,market=m,market_name=old['market_name'],anchor_node_first_successful_contact=min((e['month'] for e in events),default=None),market_first_successful_contact=min((e['month'] for e in signals if e['good']==good and e['target_market']==m),default=None),first_absorbed_market_pulse=min((e['month'] for e in delivered),default=None),first_market20=first(arrays[good+'_market_x'][:,m]>=20),first_marker=first(arrays[good+'_marker'][:,m]),first_population_half20=first(mask),peak_population_share=float(share.max()),months_population_atleast_half=int(mask.sum()),longest_consecutive_months_half=longest(mask),market_peak=float(arrays[good+'_market_x'][:,m].max()),eligible_population_at_half=float(eligible[first(mask)]) if np.any(mask) else None,coverage_precision='Exact monthly contemporaneous owned/nonzone full-market members/population; no f1 denominator removal');cases.append(dict(name=name,reference2=next(c for c in baseline['reference2']['cases'] if c['name']==name),ownership_off=old,enhanced=item))
    value=dict(arms=dict(reference2=str(BASES['reference2'].relative_to(ROOT)),ownership_off=str(BASES['ownership_off'].relative_to(ROOT)),enhanced=str(full.relative_to(ROOT))),fixed_controls='s.8/J.1517/ownership off for enhanced vs ownership-off baseline; reference2 normal retained separately',cases=cases,merchant_summary=summaries,coverage_definition=obs['eligibility'],precision='Selected3 coffee baseline markets verified complete monthly roster; other baseline markets annual full map only. Enhanced all markets exact monthly.',world_hash=read(full/'run_started.json')['world_hash']);write(DOCS/'market_comparison.json',value)
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(3,2,figsize=(13,10),layout='constrained')
    for i,case in enumerate(cases):
        for label,folder,color in [('reference2',BASES['reference2'],'#888'),('ownership_off',BASES['ownership_off'],'#2271a5')]:
            state=np.load(folder/'market_state_monthly.npz');m=case[label]['market'];axes[i,0].plot(1337+np.arange(6000)/12,state['coffee_x'][:,m],color=color,label=label,lw=1)
            sync=read(folder/'market_sync_metadata.json')['regions'][case['name']];vals=np.load(folder/'market_sync_monthly.npz');base=read(folder/'inputs/R_base.json');base=base.get('snapshot',base);w=np.array([base['locations'][n]['population'] for n in sync['names']]);elig=vals[case['name']+'_eligible'].astype(bool);den=elig@w;num=((vals[case['name']+'_x']>=20)&elig)@w;axes[i,1].plot(1337+np.arange(6000)/12,np.divide(num,den,out=np.zeros_like(num),where=den>0),color=color,label=label,lw=1)
        m=case['enhanced']['market'];den=arrays['coffee_eligible_population'][:,m];num=arrays['coffee_hot_population'][:,m];axes[i,0].plot(1337+np.arange(6000)/12,arrays['coffee_market_x'][:,m],color='#bc602c',label='merchant enhanced',lw=1.2);axes[i,1].plot(1337+np.arange(6000)/12,np.divide(num,den,out=np.zeros_like(num),where=den>0),color='#bc602c',label='merchant enhanced',lw=1.2)
        axes[i,0].set(title=case['name']+' private market x',ylabel='Market x',ylim=(0,105));axes[i,0].axhline(20,color='#666',ls='--',lw=.6);axes[i,1].set(title=case['name']+' actual hot population share',ylabel='Current eligible market population share',ylim=(0,1.04));axes[i,1].axhline(.5,color='#666',ls='--',lw=.6)
        for ax in axes[i]:ax.set_xlim(1400,1837);ax.legend(fontsize=8)
    for ax in axes[-1]:ax.set_xlabel('Calendar year')
    fig.suptitle('Merchant returns: market activation and real-market coverage\nNot a location peak or marker-only success; partial/full fatigue population retained in denominator');fig.savefig(DOCS/'three_arm_market_effect.png',dpi=180);plt.close(fig);print(json.dumps(cases,ensure_ascii=False));return value

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--prepare-baselines',action='store_true');p.add_argument('--run');a=p.parse_args()
    if a.prepare_baselines:prepare_baselines()
    if a.run:compare(ROOT/a.run)
if __name__=='__main__':main()
