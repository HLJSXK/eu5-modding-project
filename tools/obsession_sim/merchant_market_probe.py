from .retained_history import unit_config
"""Native isolated merchant-to-market proof; not a historical world experiment."""
from pathlib import Path
from copy import deepcopy
from types import SimpleNamespace
import argparse,hashlib,json,sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .graph import from_adjacency
from .worlds import Timeline,canonical_hash
from .structural import StructuralRun
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'tmp/land080_full_20261117'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def fixture(wine=False,gain=None,reverse=False,months=1200,location_f1=False,market_f1=False):
    c=unit_config('ref2_ownership_off_control');n=31;names=[f'n{i}' for i in range(n)];g=from_adjacency([() for _ in names],names=names,owner=[0]+[1]*30,group_names=['A','B'],attrs=dict(region=['france_region' if wine else 'test']*n,area=['test']*n,province=['test']*n,continent=['europe']*n,subcontinent=['western_europe']*n,raw_material=[None]*n))
    s=dict(format='obsession.world-snapshot/2',metadata=dict(date='1337.1.1',playthrough_id='explicit-isolated-merchant-market'),countries={'A':dict(capital='n0',tag='A'),'B':dict(capital='n1',tag='B')},markets={'m0':dict(center='n0',merchants={'A':1.} if reverse else {'A':1.,'B':1.}),'m1':dict(center='n1',merchants={'B':1.,'A':1.} if reverse else {'B':1.})},roads=[],locations={name:dict(owner='A' if i==0 else 'B',market='m0' if i==0 else 'm1',population=1.,culture='test',religion='catholic') for i,name in enumerate(names)})
    c['origin_markets']['coffee']=['m0']
    if gain is not None:c['fixed'].update(merchant_market_pulse=28.,merchant_market_wake=True,merchant_market_receipt_gain=gain)
    for mids in c['origin_markets'].values():
        for mid in mids:s['markets'].setdefault(mid,dict(center=None,merchants={}))
    end=deepcopy(s);end['metadata']['date']='1337.2.1';end['markets']['m0']['merchants']={'A':1.};end['markets']['m1']['merchants']={'B':1.};tl=Timeline(g,[s,end],kind='O',faith_groups=read(SOURCE/'inputs/registered_world/faith_groups.json'));tl.end=months
    r=StructuralRun(g,tl,c,read(SOURCE/'inputs/registered_world/acceptance_spec.json'),end_month=months,seed=0,events='none',mechanics_only=True);sim=r.sims['coffee'];m=tl.market_names.index('m1')
    if location_f1:sim.fatigue[1]=1.
    if market_f1:sim.market_fatigue[m]=1.
    return r,sim,m

def execute(out):
    out.mkdir(parents=True,exist_ok=False);results=[]
    for wine in [False,True]:
        for gain in [None,.16,1.]:
            r,s,m=fixture(wine,gain);rows=[];calls=[];original=s.inject
            def inject(v,amount,kind,source=None):
                old=float(s.x[v]);answer=original(v,amount,kind,source);calls.append(dict(month=s.t,node=v,kind=kind,accepted=answer,delta=float(s.x[v]-old)));return answer
            s.inject=inject;r.metrics=SimpleNamespace(observe=lambda t,run,d:rows.append([float(s.market_x[m]),float(s.market_fatigue[m]),int(s.market_hot_count[m]),float(np.mean(s.x[1:]>=20)),int(s.length)]));r.run();a=np.array(rows);hit=np.flatnonzero(a[:,0]>=20);half=np.flatnonzero(a[:,3]>=.5);label=('wine' if wine else 'B0')+'_'+('baseline' if gain is None else str(gain));np.savez_compressed(out/(label+'.npz'),monthly=a);assert len(calls)==1 and calls[0]['month']==0 and calls[0]['accepted'];assert all(f==served for _,f,served in s.calendar_service_audit)
            results.append(dict(case=label,one_actual_contact=calls[0],market_first20=int(hit[0]) if len(hit) else None,market_peak=float(a[:,0].max()),first_half_population20=int(half[0]) if len(half) else None,peak_population_share=float(a[:,3].max()),pulse_ledger=getattr(s,'merchant_market_ledger',[]),all_actual_frontiers_served=True,peak_U=max(r.ledger),normal_budget=r.config['fixed']['budget'],state_hash=canonical_hash(dict(x={g:sim.x.tolist() for g,sim in r.sims.items()},f={g:sim.fatigue.tolist() for g,sim in r.sims.items()},U={g:sim.U for g,sim in r.sims.items()},RNG={g:[sim.contact_rng.getstate(),sim.ownership_rng.getstate()] for g,sim in r.sims.items()},FIFO={g:[sim.head,sim.tail,sim.length,list(sim.q)] for g,sim in r.sims.items()}))))
            print(json.dumps({k:v for k,v in results[-1].items() if k not in ['pulse_ledger','state_hash']},ensure_ascii=False),flush=True)
    checks={}
    for label,kwargs in [('reverse',dict(reverse=True)),('location_f1',dict(location_f1=True)),('market_f1',dict(market_f1=True))]:
        r,s,m=fixture(False,1.,months=12,**kwargs);rows=[];r.metrics=SimpleNamespace(observe=lambda t,run,d:rows.append([float(s.x[1]),float(s.market_x[m]),float(np.mean(s.x[1:]>=20))]));r.run();a=np.array(rows);ledger=s.merchant_market_ledger;queue=next(x for x in ledger if x['type']=='merchant_market_queue');delivery=next(x for x in ledger if x['type']=='merchant_market_consume')
        if label=='reverse':assert queue['reverse'] and queue['contact_pair_market']==m and m not in queue['source_markets'] and a[0,1]==0 and a[1,1]>=20
        if label=='location_f1':assert not queue['location_accepted'] and delivery['actual_delta']>0 and np.all(a[:,0]==0) and a[1,2]>=29/30
        if label=='market_f1':assert queue['location_accepted'] and delivery['actual_delta']==0 and delivery['status']=='market_full_fatigue' and np.all(a[:,1]==0)
        checks[label]=dict(pass_=True,queue=queue,delivery=delivery)
    r,s,m=fixture(False,1.,months=12);s.t=0;s.market_strength_month=0;s.market_strength[m]=23.;s.merchant_native_strength[m]=-5.;s.merchant_external_strength[m]=28.;s.fatigue[1]=1.;s.x[1]=80.;s.snapshot_any_hot_senders();assert s.sender_snapshot[1];s.local_reaction();assert 20<=s.x[1]<80;_,_,cool=s.local_terms(1,s.P.p,1.,float(s.x[1]));assert cool<0
    s.fatigue[1]=.5;_,_,partial=s.local_terms(1,s.P.p,1.,float(s.x[1]));assert partial>0;checks['component_fatigue_gate']=dict(pass_=True,fullf_native_cooling=cool,partialf_combined_offer=partial,hot_f1_still_sender=True,after_reaction_x=float(s.x[1]))
    write(out/'results.json',dict(scope='Isolated native fixture: actual one Bernoulli contact at0, residency removed at1; no adjacency edges; not world performance',cases=results,checks=checks));return results

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',required=True);args=ap.parse_args();execute(ROOT/args.out)
if __name__=='__main__':main()
