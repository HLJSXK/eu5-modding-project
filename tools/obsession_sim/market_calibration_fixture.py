"""Fixed-saved-N curve plus real StructuralRun cohort/queue stress fixture, not world prediction."""
from pathlib import Path
import json
import numpy as np
from .local_excitable import excitable_substep
from .structural import StructuralRun
from .test_structural import chain_world,SPEC
from .graph import from_adjacency
from .worlds import Timeline
ROOT=Path(__file__).resolve().parents[2]

def fixed_curve():
    parent=ROOT/'tmp/obsession_market_phase_full_20261114';a=np.load(parent/'market_state_monthly.npz');N=a['coffee_N'];x=np.zeros(N.shape[1]);f=np.zeros_like(x);xs=[];deltas=[]
    for n in N:
        old=x.copy();z=x/100.
        for _ in range(2):z,f,_=excitable_substep(z,f,h=.5,heps=.5*.00175,T=.06,rule='retain')
        reaction=z*100.;reaction[reaction<1e-5]=0;x=np.minimum(100.,reaction+.003*n);x[x<1e-5]=0;xs.append(x.copy());deltas.append(x-old)
    X=np.array(xs);dx=np.array(deltas);z=X/100.
    I=.20*np.maximum(dx,0.)-96*z*z*(1-z)*np.minimum(1.,np.maximum(-dx,0.)/.01)
    return parent,X,dx,I

def cohort_case(city,months=600):
    parent,X,dx,I=fixed_curve();meta=json.loads((parent/'market_state_metadata.json').read_text());loc=np.load(parent/'market_sync_monthly.npz');summary=json.loads((ROOT/'docs/design/obsession/experiments/market_phase_output/synchronization.json').read_text());row=summary['regions'][city];m=meta['market_names'].index(row['market_id']);hits=np.flatnonzero(X[:,m]>=20);start=int(hits[0]);end=start
    while end<6000 and X[end,m]>=20:end+=1
    peak=start+int(np.argmax(X[start:end,m]));neg=peak+1+int(np.flatnonzero(dx[peak+1:,m]<0)[0]);rise=start
    while rise>0 and dx[rise-1,m]>0:rise-=1
    oldrise=row['positive_run_start_containing_first20'];valid=loc[city+'_eligible'][max(0,oldrise-1)].astype(bool);x0=loc[city+'_x'][max(0,oldrise-1),valid];f0=loc[city+'_f'][max(0,oldrise-1),valid];n=len(x0)
    template,state=chain_world(n+1);graph=from_adjacency([tuple(range(1,n+1))]+[(0,)]*n,names=template.names,owner=[0]*(n+1),group_names=['A'],attrs=template.attrs)
    state['markets']['m']['center']='n1';state['markets']['donor']=dict(center='n0',merchants={});state['locations']['n0']['market']='donor'
    for record in state['locations'].values():record['religion']='catholic'
    cfg=json.loads((parent/'run_started.json').read_text())['config'];cfg['fixed']['market_count_per_location']=.003
    T=min(months,6000-rise);run=StructuralRun(graph,Timeline(graph,[state],kind='R',faith_groups={'catholic':'christian'}),cfg,SPEC,end_month=T,seed=0);sim=run.sims['coffee'];sim.open_wave();sim.x[1:]=x0;sim.fatigue[1:]=f0;sim.inject(0,28,'event',{})
    B=0. if city=='London' else .550538;run.preemption_load=lambda *args:B;run.process_events=lambda t:None
    def prepare(s):
        if s is sim:s.inject(0,28,'event',{})
    run.prepare_good=prepare;snapshot=sim.snapshot_market_strength;market=run.state.market[1]
    def forced_snapshot():
        snapshot();sim.market_strength[market]=float(I[rise+sim.t,m])
    sim.snapshot_market_strength=forced_snapshot
    rows=[];observe=run.metrics.observe
    def observe_month(t,r,d):observe(t,r,d);rows.append(sim.x[1:].copy())
    run.metrics.observe=observe_month;run.run();assert len(rows)==T
    Y=np.array(rows);onset=neg-rise;hot=Y[onset-1]>=20;exits=np.full(n,-1,dtype=int)
    for k in range(onset,T):exits[(exits<0)&hot&(Y[k]<20)]=k-onset
    observed=exits[exits>=0]
    return dict(scope='Fixed prior-world N feeds an externally prescribed market curve; real location reaction/H.7/B/FIFO/star adjacency. Not closed market-location world feedback or a historical score prediction.',city=city,actual_months=T,locations=n,market_first20=start,positive_run_start=rise,cooling_onset_relative=onset,max_hot_fraction=float((Y>=20).mean(axis=1).max()),hot_before_negative=int(hot.sum()),hot_at120=int(((Y[onset+120]>=20)&hot).sum()),whole_cohort_hot_at120=int((Y[onset+120]>=20).sum()),first_exit_median=float(np.median(observed)) if len(observed) else None,right_censored=int((hot&(exits<0)).sum()),max_source_neighbor_dose=.144,competition_B=B,market_scheduling_added=False)
