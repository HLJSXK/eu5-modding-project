"""Conditional remote-input dose screen on selected unbudgeted monthly trace."""

from pathlib import Path

from copy import deepcopy

from collections import defaultdict

import argparse,gzip,hashlib,json,time

import numpy as np

from .parameter_diagnostics import micro

from .parameter_diagnostics import StructuralRun, Timeline, from_adjacency, canonical_hash

ROOT=Path(__file__).resolve().parents[2]

BASE=ROOT/'tmp/obsession_calendar_slow_p004_T006_20261111'

OUT=ROOT/'docs/design/obsession/experiments/channel_dose'

CANDIDATES=[('baseline',28.),('dose14',14.)]



def single_pulse_micro(config,topology='chain',competition=False,months=1200,religion='sunni',signal=28,isolated=False):

    n=13

    edges=[(i,i+1) for i in range(n-1)]

    if topology=='hub':edges=[(0,i) for i in range(1,n)]

    if topology=='bottleneck':edges=[(i,j) for start in (0,6) for i in range(start,start+6) for j in range(i+1,start+6)]+[(5,6),(11,12)]

    adj=[tuple(j if i==v else i for i,j in edges if v in (i,j)) for v in range(n)]

    names=[f'n{i}' for i in range(n)]

    g=from_adjacency(adj,names=names,owner=[0]*n,group_names=['A'],attrs={'region':['test']*n,'continent':['asia']*n,'subcontinent':['test']*n,'raw_material':[None]*n})

    snap=dict(format='obsession.world-snapshot/2',metadata=dict(date='1337.1.1',playthrough_id='parameter-micro'),countries={'A':dict(capital='n0',tag='A')},markets={'m':dict(center='n0',merchants={'A':1.})},roads=[],locations={name:dict(owner='A',market='m',population=1.,culture='test',religion=religion) for name in names})

    cfg=deepcopy(config);cfg['initial_customs']={};cfg['fixed']['origin_start']=[2500,2501]

    if isolated:cfg['params'].update(internal_rate=0.,lambda_contact=0.,lambda_ownership=0.)

    spec=json.loads((ROOT/'tools/obsession_sim/acceptance_spec.json').read_text())

    r=StructuralRun(g,Timeline(g,[snap],kind='R',faith_groups={'sunni':'muslim','catholic':'christian'}),cfg,spec,end_month=months,mechanics_only=True)

    coffee,tea=r.sims['coffee'],r.sims['tea']

    coffee.open_wave();coffee.inject(0,signal,'event',{'fixture':'finite pulse'})

    if competition:

        tea.open_wave()

        if competition=='incumbent':

            for v in range(n):tea.inject(v,70,'event',{'fixture':'incumbent'})

            for _ in range(cfg['fixed']['aggregate_slices']):tea.refresh_aggregates()

        else:tea.inject(n-1,28,'event',{'fixture':'finite rival pulse'})

    trace=[];ftrace=[];original=coffee._finish_month

    def observe(*args):

        original(*args);trace.append(coffee.x.copy());ftrace.append(coffee.fatigue.copy())

    coffee._finish_month=observe;r.run();x=np.asarray(trace);assert len(x)==months

    hits=[int(np.flatnonzero(x[:,v]>=20)[0]) if np.any(x[:,v]>=20) else None for v in range(n)]

    peak_month=int(np.argmax(x[:,0]));after=np.flatnonzero(x[peak_month:,0]<20)

    return dict(actual_config_hash=canonical_hash(cfg),isolated=isolated,topology=topology,competition=competition,religion=religion,signal=signal,max_x=float(x.max()),end_max_x=float(x[-1].max()),max_fatigue=float(np.max(ftrace)),arrivals20=hits,reached=sum(t is not None for t in hits),last_arrival=max((t for t in hits if t is not None),default=None),source_peak=float(x[:,0].max()),source_peak_month=peak_month,source_below20_after_peak=int(peak_month+after[0]) if len(after) else None,end_hot=int((x[-1]>=20).sum()),end_source=float(x[-1,0]),tea_end_hot=int((tea.x>=20).sum()))





def main():

    OUT.mkdir(parents=True,exist_ok=True);m=json.loads((BASE/'manifest.json').read_text(encoding='utf-8'));archive=np.load(BASE/'trace.npz');d={k:archive[k] for k in archive.files};archive.close();events=json.loads((BASE/'events.json').read_text(encoding='utf-8'));cfg=m['actual_config'];ids=m['ids'];ix={v:j for j,v in enumerate(ids)};edges=m['edges'];byedge={v:[k for k,e in enumerate(edges) if e[0]==v] for v in ids};ev=defaultdict(list)

    for e in events:

        if e['accepted']:ev[e['month']].append(e)

    def replay(center,p,T,dose):

        start=int(np.flatnonzero(d['source'][:,ix[center]]>0)[0]) if center==7348 else min(e['month'] for e in events if e['node']==center and e['accepted']);end=start+480

        patch=m['neighborhoods'][str(center)];js=[ix[v] for v in patch];pi={v:j for j,v in enumerate(patch)};x=d['start_x'][start,js].copy();f=d['start_f'][start,js].copy();xx=[];ff=[];missing_positive=[];missing_required=[]

        for t in range(start,end):

            for e in ev[t]:

                if e['node'] in pi:x[pi[e['node']]]=min(100.,x[pi[e['node']]]+e['requested']*dose/28.)

            z=x/100;A=d['affinity'][t,js]*d['policy'][t,js]/(1+d['B'][t,js]);B=d['B'][t,js];ban=d['ban'][t,js]

            for _ in range(2):

                gg=z*(1-z)*(z-T);dz=A*np.maximum(gg,0)+ban*(np.minimum(gg,0)-f*z-B*z/100);z,f=z+.5*dz,f+.001*(z-f)

            x=z*100;x[x<1e-5]=0;f[(x==0)&(f<1e-7)]=0

            needed={k for k,value in enumerate(x) if value>0}

            for k in tuple(needed):needed.update(pi[u] for u in m['neighbors'][str(patch[k])] if u in pi)

            scheduled={pi[ids[j]] for j in js if d['serve_count'][t,j]>0}

            missing_positive.append(len({k for k,value in enumerate(x) if value>0}-scheduled));missing_required.append(len(needed-scheduled))

            for j in sorted(js,key=lambda j:d['serve_order'][t,j] if d['serve_order'][t,j]>=0 else 1e9):

                if not d['serve_count'][t,j]:continue

                v=ids[j];k=pi[v];old=x[k];I=cfg['params']['internal_rate']*d['open_market'][t,j]*d['serve_A'][t,j] if old>=1 else 0.;y=old+I+d['source'][t,j];pp=d['serve_p'][t,j]*(p/cfg['params']['p'])

                for ek in byedge[v]:

                    u=edges[ek][1];value=x[pi[u]] if u in pi else d['edge_x'][t,ek];assert np.isfinite(value);y+=pp*value

                y=min(100.,y);y=0. if y<1e-5 else y

                if abs(y-old)>cfg['fixed']['delta'] or (y==0 and old!=0):x[k]=y

            xx.append(x.copy());ff.append(f.copy())

        xx=np.asarray(xx);ff=np.asarray(ff);nj=[pi[v] for v in m['neighbors'][str(center)]];first={str(patch[k]):int(start+np.flatnonzero(xx[:,k]>=20)[0]) if np.any(xx[:,k]>=20) else None for k in nj}

        row=dict(center=center,start=start,end=end,neighbor_first20=first,reached=sum(v is not None for v in first.values()),neighbor_count=len(nj),last_arrival_month=max((v for v in first.values() if v is not None),default=None),center_peak=float(xx[:,pi[center]].max()),center_hot_months=int((xx[:,pi[center]]>=20).sum()),end_hot=int((xx[-1]>=20).sum()),actual_x_error=float(np.max(np.abs(xx-d['end_x'][start:end,js]))),actual_f_error=float(np.max(np.abs(ff-d['end_f'][start:end,js]))))

        last=row['last_arrival_month'];stop=(last-start+1) if row['reached']==row['neighbor_count'] else end-start

        row.update(missing_positive_node_months=sum(missing_positive),missing_required_node_months=sum(missing_required),missing_required_to_full_first_hop=sum(missing_required[:stop]),calendar_valid_to_full_first_hop=not any(missing_required[:stop]),reached_in_first240=sum(v is not None and v<start+240 for v in first.values()))

        if dose==28 and p==cfg['params']['p'] and T==cfg['fixed']['local_excitable_T']:assert row['actual_x_error']<1e-8 and row['actual_f_error']<1e-10,row

        return row

    rows=[];begin=time.perf_counter()

    for name,dose in CANDIDATES:

        p,T=.004,.06

        c=deepcopy(cfg);c['params']['p']=p;c['fixed']['local_excitable_T']=T;c['fixed']['contact_amount']=dose

        patches=[replay(v,p,T,dose) for v in [7348,2708,381]]


        cases=[single_pulse_micro(c,top,False,1200,religion,dose,True) for top in ['chain','hub','bottleneck'] for religion in ['sunni','catholic']]

        signals=[micro(c,top,False,1200,religion,2,True) for top in ['chain','hub','bottleneck'] for religion in ['sunni','catholic']]

        rows.append(dict(name=name,dose=dose,p=p,T=T,eps=.002,actual_config=c,patches=patches,isolated_calendar_micro=cases,finite_signal2=signals))

        print(name,'patch',[(a['center'],a['reached'],a['last_arrival_month']) for a in patches],'micro',[(a['reached'],a['last_arrival'],a['end_hot']) for a in cases],'signal2',[a['reached'] for a in signals],flush=True)

        (OUT/'screen.json').write_text(json.dumps(dict(format='obsession.channel-dose-screen/1',runtime_hash=m['runtime_hash'],world_hash=m['world_hash'],graph_hash=m['graph_hash'],baseline_trace_sha256=hashlib.sha256((BASE/'trace.npz').read_bytes()).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),elapsed_seconds=time.perf_counter()-begin,assumptions=['Production micro uses calendar_fifo, aggregate_slices1,event_country_slice1. Patch schedules are frozen from baseline and may omit newly-needed candidate services; flagged patch delays are NOT calendar-mode speed evidence.','Patch replay freezes actual accepted requests, monthly environment/market boundary and service order; patch neighbors evolve within branch. It is a prefilter, not a global counterfactual.','Isolated micro removes contact/ownership/internal only to measure finite adjacency pulses and extinction; global candidates retain all channels.'],rows=rows),ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
