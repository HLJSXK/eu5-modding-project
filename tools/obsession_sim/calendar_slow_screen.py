"""Finite p/T screening on the current unbudgeted monthly model only."""
from pathlib import Path
from copy import deepcopy
from collections import defaultdict
import argparse,gzip,hashlib,json,time
import numpy as np
from .parameter_diagnostics import micro
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'tmp/obsession_calendar_accuracy_20261111'
OUT=ROOT/'docs/design/obsession/experiments/calendar_slowdown'
CANDIDATES=[('baseline',.008,.10),('p006_T009',.006,.09),('p0048_T008',.0048,.08),('p004_T006',.004,.06)]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--patch-only',action='store_true');parser.add_argument('--updated-backup',action='store_true');args=parser.parse_args();
    global BASE,OUT,CANDIDATES
    if args.updated_backup:
        BASE=ROOT/'tmp/obsession_calendar_slow_p0048_T008_20261111';OUT=ROOT/'docs/design/obsession/experiments/calendar_slowdown/updated_backup_cf';CANDIDATES=[('failed_actual',.0048,.08),('backup_p004_T006',.004,.06)]
    prior=json.loads((OUT/'screen_initial.json').read_text()) if args.patch_only else None
    OUT.mkdir(exist_ok=True);m=json.loads((BASE/'manifest.json').read_text(encoding='utf-8'));archive=np.load(BASE/'trace.npz');d={k:archive[k] for k in archive.files};archive.close();events=json.loads((BASE/'events.json').read_text(encoding='utf-8'));cfg=m['actual_config'];ids=m['ids'];ix={v:j for j,v in enumerate(ids)};edges=m['edges'];byedge={v:[k for k,e in enumerate(edges) if e[0]==v] for v in ids};ev=defaultdict(list)
    for e in events:
        if e['accepted']:ev[e['month']].append(e)
    def replay(center,p,T):
        start=int(np.flatnonzero(d['source'][:,ix[center]]>0)[0]) if center==7348 else min(e['month'] for e in events if e['node']==center and e['accepted']);end=start+480
        patch=m['neighborhoods'][str(center)];js=[ix[v] for v in patch];pi={v:j for j,v in enumerate(patch)};x=d['start_x'][start,js].copy();f=d['start_f'][start,js].copy();xx=[];ff=[];missing_positive=[];missing_required=[]
        for t in range(start,end):
            for e in ev[t]:
                if e['node'] in pi:x[pi[e['node']]]=min(100.,x[pi[e['node']]]+e['requested'])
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
        if p==cfg['params']['p'] and T==cfg['fixed']['local_excitable_T']:assert row['actual_x_error']<1e-8 and row['actual_f_error']<1e-10,row
        return row
    rows=[];begin=time.perf_counter()
    for name,p,T in CANDIDATES:
        c=deepcopy(cfg);c['params']['p']=p;c['fixed']['local_excitable_T']=T
        patches=[replay(v,p,T) for v in [7348,2708,381]]
        oldrow=next(r for r in prior['rows'] if r['name']==name) if prior else None
        cases=[] if args.updated_backup else oldrow['isolated_calendar_micro'] if prior else [micro(c,top,False,1200,religion,28,True) for top in ['chain','hub','bottleneck'] for religion in ['sunni','catholic']]
        signals=[] if args.updated_backup else oldrow['finite_signal2'] if prior else [micro(c,top,False,1200,religion,2,True) for top in ['chain','hub','bottleneck'] for religion in ['sunni','catholic']]
        rows.append(dict(name=name,p=p,T=T,eps=.002,actual_config=c,patches=patches,isolated_calendar_micro=cases,finite_signal2=signals))
        print(name,'patch',[(a['center'],a['reached'],a['last_arrival_month']) for a in patches],'micro',[(a['reached'],a['last_arrival'],a['end_hot']) for a in cases],'signal2',[a['reached'] for a in signals],flush=True)
        (OUT/'screen.json').write_text(json.dumps(dict(format='obsession.calendar-slow-screen/1',runtime_hash=m['runtime_hash'],world_hash=m['world_hash'],graph_hash=m['graph_hash'],baseline_trace_sha256=hashlib.sha256((BASE/'trace.npz').read_bytes()).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),micro_reused_from_initial=bool(prior),initial_screen_sha256=hashlib.sha256((OUT/'screen_initial.json').read_bytes()).hexdigest() if prior else None,elapsed_seconds=time.perf_counter()-begin,assumptions=['Production micro uses calendar_fifo, aggregate_slices1,event_country_slice1. Patch schedules are frozen from baseline and may omit newly-needed candidate services; flagged patch delays are NOT calendar-mode speed evidence.','Patch replay freezes actual accepted requests, monthly environment/market boundary and service order; patch neighbors evolve within branch. It is a prefilter, not a global counterfactual.','Isolated micro removes contact/ownership/internal only to measure finite adjacency pulses and extinction; global candidates retain all channels.'],rows=rows),ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
