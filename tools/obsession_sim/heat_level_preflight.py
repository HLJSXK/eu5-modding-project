"""Short native heat-level checks; no historical full experiment or publication."""
from pathlib import Path
from copy import deepcopy
from types import SimpleNamespace
import argparse,json,sys
import numpy as np
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .merchant_market_probe import fixture,read,SOURCE
from .structural import StructuralRun
from .worlds import canonical_hash, Timeline

def state_hash(r):
    return canonical_hash({'x':{g:v.x.tolist() for g,v in r.sims.items()},'f':{g:v.fatigue.tolist() for g,v in r.sims.items()},'market_x':{g:v.market_x.tolist() for g,v in r.sims.items()},'market_f':{g:v.market_fatigue.tolist() for g,v in r.sims.items()},'U':{g:v.U for g,v in r.sims.items()},'ledger':r.ledger,'rng':{g:[v.contact_rng.getstate(),v.ownership_rng.getstate()] for g,v in r.sims.items()},'FIFO':{g:[v.head,v.tail,v.length,list(v.q)] for g,v in r.sims.items()}})

def execute(out,golden):
    out.mkdir(parents=True,exist_ok=False);legacy=[]
    expected=read(golden)['cases']
    for wine in (False,True):
        r,s,_=fixture(wine,.008,months=120);r.config['fixed']['merchant_market_wake']=False;s.merchant_market_wake=False;r.run();assert state_hash(r)==next(x['state_hash'] for x in expected if x['wine']==wine);legacy.append({'wine':wine,'state_U_RNG_FIFO_exact':True})
    results=[]
    for mode in ('phase_delta','heat_level'):
        for wine in (False,True):
            base,_,_=fixture(wine,.008,months=1200);cfg=deepcopy(base.config);cfg['fixed']['merchant_market_wake']=False
            if mode=='heat_level':cfg['fixed'].update(market_positive_output='heat_level',market_heat_level_rate=.6)
            graph=deepcopy(base.sims['coffee'].g);graph.incoming=[()]+[tuple(j for j in (i-1,i+1) if 1<=j<=30) for i in range(1,31)];graph.outgoing=deepcopy(graph.incoming)
            r=StructuralRun(graph,base.timeline,cfg,read(SOURCE/'inputs/registered_world/acceptance_spec.json'),end_month=1200,seed=0,events='none',mechanics_only=True);s=r.sims['coffee'];m=r.timeline.market_names.index('m1');rows=[]
            r.metrics=SimpleNamespace(observe=lambda t,run,d:rows.append([t,float(s.market_x[m]),float(s.market_fatigue[m]),float(s.merchant_native_strength[m]),float(s.x[2]),float(np.mean(s.x[1:]>=20)),float(s.fatigue[2])]))
            r.run();a=np.array(rows);hit=np.flatnonzero(a[:,4]>=20);half=np.flatnonzero(a[:,5]>=.5);pulses=[x for x in s.merchant_market_ledger if x['type']=='merchant_market_consume' and x['actual_delta']>0];assert len(pulses)==1 and all(x['wake_members']==0 and x['new_queue_entries']==0 for x in pulses);assert all(f==served for _,f,served in s.calendar_service_audit)
            row={'mode':mode,'wine':wine,'actual_absorbed_pulses':1,'first_cold_neighbor20':int(hit[0]) if len(hit) else None,'first_half_population20':int(half[0]) if len(half) else None,'peak_share':float(a[:,5].max()),'half_months':int((a[:,5]>=.5).sum()),'last_share':float(a[-1,5]),'wake_zero':True,'actual_FIFO_complete':True}
            if mode=='heat_level' and wine:
                assert len(hit) and hit[0]>1 and len(half) and half[0]>1
                s.market_x[m]=100.;s.market_fatigue[m]=0.;s.market_strength_month=None;s.snapshot_market_strength();assert abs(s.market_native_positive[m]-.24)<1e-12;row['plateau_positive_raw']=float(s.market_native_positive[m])
                s.market_native_positive[m]=2.;s.market_native_cooling[m]=-1.;s.merchant_native_strength[m]=1.;s.merchant_external_strength[m]=.5;s.market_strength[m]=1.5;s.market_strength_month=s.t;s.fatigue[2]=1.;s.task_terms=None;_,_,full=s.local_terms(2,s.P.p,1.,float(s.x[2]));s.fatigue[2]=.5;s.task_terms=None;_,_,partial=s.local_terms(2,s.P.p,1.,float(s.x[2]));assert full<0 and partial>0
                s.merchant_market_pulse=0.;s.market_strength[m]=1.;s.fatigue[2]=1.;s.task_terms=None;_,_,plain=s.local_terms(2,s.P.p,1.,float(s.x[2]));assert plain<0;row.update(fullf_offer=full,partialf_offer=partial,no_merchant_fullf_offer=plain)
            results.append(row);np.savez_compressed(out/('chain_'+mode+('_wine' if wine else '_B0')+'.npz'),monthly=a)
    report={'scope':'Real receiver adjacency chain, one true merchant contact then residency removed; no wake or historical calibration.','legacy':legacy,'cases':results};(out/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');return report

def calibrate_clock(out,relative_scale,months,goods=('coffee',),keep_residency=False,rise_per_month=0.):
    out.mkdir(parents=True,exist_ok=False);cases=[]
    for good in goods:
        for wine in (False,True):
            base,_,_=fixture(wine,.008,months=months);cfg=deepcopy(base.config);cfg['fixed'].update(merchant_market_wake=False,market_positive_output='heat_level',market_heat_level_rate=.3/relative_scale,market_time_scale=relative_scale)
            if rise_per_month:cfg['fixed']['market_heat_rise_per_month']=rise_per_month
            for g in cfg['origin_markets']:cfg['origin_markets'][g]=['m0'] if g==good else []
            graph=deepcopy(base.sims['coffee'].g);graph.incoming=[()]+[tuple(j for j in (i-1,i+1) if 1<=j<=30) for i in range(1,31)];graph.outgoing=deepcopy(graph.incoming)
            timeline=base.timeline
            if keep_residency:
                snapshots=deepcopy(base.timeline.snapshots)
                for snapshot in snapshots[1:]:
                    for mid in ('m0','m1'):snapshot['markets'][mid]['merchants']=deepcopy(snapshots[0]['markets'][mid]['merchants'])
                timeline=Timeline(graph,snapshots,kind='O',faith_groups=base.timeline.faith_groups);timeline.end=months
            r=StructuralRun(graph,timeline,cfg,read(SOURCE/'inputs/registered_world/acceptance_spec.json'),end_month=months,seed=0,events='none',mechanics_only=True);sim=r.sims[good];m=r.timeline.market_names.index('m1');rows=[]
            r.metrics=SimpleNamespace(observe=lambda t,run,d:rows.append([t,float(sim.market_x[m]),float(sim.market_fatigue[m]),float(sim.market_native_positive[m]),float(sim.market_native_cooling[m]),float(sim.x[2]),float(np.mean(sim.x[1:]>=20)),float(sim.fatigue[2]),float(sim.market_response_heat[m] if rise_per_month else sim.market_x[m]-sim.merchant_external_delta[m]),float(sim.market_x[m]-sim.merchant_external_delta[m])]))
            r.run();values=np.asarray(rows);events=[x for x in sim.merchant_market_ledger if x['type']=='merchant_market_consume' and x['actual_delta']>0];assert (len(events)>=1 if keep_residency else len(events)==1) and all(x['wake_members']==0 and x['new_queue_entries']==0 for x in events);assert all(f==served for _,f,served in sim.calendar_service_audit);start=events[0]['month'];half=np.flatnonzero(values[:,6]>=.5);cold=np.flatnonzero(values[:,5]>=20);retreat=np.flatnonzero((np.arange(months)>half[0])&(values[:,6]<.5)) if len(half) else []
            if rise_per_month:
                previous=0.
                for native_x,actual_h in zip(values[:,9],values[:,8]):
                    previous=min(native_x,previous+rise_per_month);assert abs(previous-actual_h)<1e-10
                assert np.all(values[:,8]<=values[:,9]+1e-12)
                sim.market_response_heat[m]=100.
            sim.market_x[m]=100.;sim.market_fatigue[m]=0.;sim.market_strength_month=None;sim.snapshot_market_strength();assert abs(sim.market_native_positive[m]-.24)<1e-12
            row={'good':good,'wine':wine,'rise_per_month':rise_per_month,'first_pulse_supply_H':float(values[start,8]),'supply_heat_always_le_real_native_Mx':bool(np.all(values[:,8]<=values[:,9]+1e-12)),'relative_scale':relative_scale,'effective_scale':relative_scale*cfg['fixed']['endogenous_time_scale'],'heat_level_rate':cfg['fixed']['market_heat_level_rate'],'mature_raw_positive':float(sim.market_native_positive[m]),'first_absorbed_month':start,'first_cold_neighbor20':int(cold[0]) if len(cold) else None,'first_half_population20':int(half[0]) if len(half) else None,'delay_from_absorbed_months':int(half[0])-start if len(half) else None,'first_retreat_below_half':int(retreat[0]) if len(retreat) else None,'last_share':float(values[-1,6]),'peak_share':float(values[:,6].max()),'half_months':int((values[:,6]>=.5).sum()),'months':months,'normal_FIFO_complete':True,'single_absorbed_pulse':len(events)==1,'actual_absorbed_pulses':len(events),'kept_real_residency':keep_residency,'first_market90':int(np.flatnonzero(values[:,1]>=90)[0]) if (values[:,1]>=90).any() else None,'wake_zero':True};cases.append(row);np.savez_compressed(out/(good+('_wine' if wine else '_B0')+'.npz'),monthly=values);print(json.dumps(row),flush=True)
    report={'scope':'Tiny actual chain, one true merchant contact, no further contacts; clock calibration, not historical-world performance. Local clock, fatigue rules, J and mature .24 dose unchanged. Market fatigue/cooling clock slows with rise clock.','cases':cases};(out/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True);p.add_argument('--legacy-golden');p.add_argument('--calibrate-clock',action='store_true');p.add_argument('--relative-scale',type=float,default=.025);p.add_argument('--months',type=int,default=1200);p.add_argument('--goods',default='coffee');p.add_argument('--keep-residency',action='store_true');p.add_argument('--heat-rise-per-month',type=float,default=0.);a=p.parse_args()
    if a.calibrate_clock:
        if not 0<a.relative_scale<=.5 or a.months<1:raise ValueError('Invalid short clock calibration')
        calibrate_clock(Path(a.out),a.relative_scale,a.months,tuple(a.goods.split(',')),a.keep_residency,a.heat_rise_per_month)
    else:
        if not a.legacy_golden:raise ValueError('Legacy golden is required')
        print(json.dumps(execute(Path(a.out),Path(a.legacy_golden)),indent=2))
if __name__=='__main__':main()
