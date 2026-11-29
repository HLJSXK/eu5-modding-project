"""Real-edge11-node bridge conditional probes, never a whole-world counterfactual."""
from pathlib import Path
import json,gzip,base64,hashlib
import numpy as np
from .graph import load_json,from_adjacency
from .worlds import Timeline
from .structural import StructuralRun
from .test_structural import SPEC
ROOT=Path(__file__).resolve().parents[2]
NAMES=['uskudar','constantinople','silivri','corlu','malgara','kirklareli','elhovo','hiambouli','sliven','tryavna','tarnovo']

def one_case(fixed_window,remove_negative,months=900,late=False,observe=False):
    parent=ROOT/'tmp/obsession_market_calibration_full_20261114';original=load_json(parent/'inputs/graph/eu5_1337.json');base=json.loads((parent/'inputs/R_base.json').read_text());base=base['snapshot'];cfg=json.loads((parent/'run_started.json').read_text())['config'];states=np.load(parent/'market_state_monthly.npz');market_names=json.loads((parent/'market_state_metadata.json').read_text())['market_names']
    ids=[original.names.index(n) for n in NAMES];index={v:i for i,v in enumerate(ids)};attrs={k:[values[v] for v in ids] for k,values in original.attrs.items()};owners=sorted({base['locations'][n]['owner'] for n in NAMES})
    graph=from_adjacency([tuple(index[u] for u in original.outgoing[v] if u in index) for v in ids],names=NAMES,owner=[owners.index(base['locations'][n]['owner']) for n in NAMES],group_names=owners,attrs=attrs)
    snapshot=dict(format='obsession.world-snapshot/2',metadata=dict(date='1337.1.1',playthrough_id='conditional_bridge'),countries={name:base['countries'][name] for name in owners},markets={name:base['markets'][name] for name in ['11','10']},roads=[],locations={name:base['locations'][name] for name in NAMES})
    donor=NAMES.index('elhovo');receiver=NAMES.index('hiambouli');start=2568
    annual=json.loads(gzip.decompress((parent/'annual_coffee.json.gz').read_bytes()));frame=next(i for i,r in enumerate(annual['frames']) if r['month']==start);initial=np.frombuffer(base64.b64decode(annual['x_frames'][frame]['values_b64']),dtype='<u2').astype(float)*100/65535
    run=StructuralRun(graph,Timeline(graph,[snapshot],kind='R',faith_groups=base['religion_groups']),cfg,SPEC,end_month=months,seed=0);sim=run.sims['coffee'];sim.open_wave();sim.x[donor]=initial[ids[donor]];sim.x[receiver]=initial[ids[receiver]]
    for v in np.flatnonzero(sim.x>0):
        sim.U+=sim._push(int(v))
        for u in sim.g.outgoing[v]:sim.U+=sim._push(u)
    run.prepare_good=lambda s:None;run.process_events=lambda t:None
    snapshot_market=sim.snapshot_market_strength
    def prescribed_market():
        snapshot_market()
        for m,name in enumerate(run.timeline.market_names):
            original_market=market_names.index(name);t=start+sim.t;value=float(states['coffee_I'][t,original_market])
            if late:
                z=float(states['coffee_x'][t,original_market])/100.;delta=float(states['coffee_delta_x'][t,original_market]);q=min(1.,max(-delta,0.)/.01)
                e0=96*z*z*(1-z);L=29524.5*z**4*(1-z)**8;a=min(1.,max(0.,(z-.2)/.1));w=a*a*(3-2*a);envelope=(1-w)*min(e0,L)+w*L
                value=.2*max(delta,0.)-envelope*q
            sim.market_strength[m]=max(value,0.) if remove_negative else value
    sim.snapshot_market_strength=prescribed_market
    if fixed_window:
        begin=sim.begin_month
        def boundary_begin():
            value=28. if sim.t<108 else 0.
            if sim.x[donor]!=value:
                sim.x[donor]=value;sim.U+=sim._push(donor)
                for u in sim.g.outgoing[donor]:sim.U+=sim._push(u)
            return begin()
        sim.begin_month=boundary_begin
    if observe:
        from .bridge_observer import BridgeObserver
        run.bridge_observer=BridgeObserver(run,graph,months)
    rows=[];observe_metric=run.metrics.observe
    def record(t,r,d):observe_metric(t,r,d);rows.append((t,sim.x.copy(),sim.sender_snapshot.copy(),sim.fatigue.copy()))
    run.metrics.observe=record;run.run();assert [r[0] for r in rows]==list(range(months));x=np.array([r[1] for r in rows]);eligible=np.array([r[2] for r in rows]);out={}
    def first(mask):return int(np.flatnonzero(mask)[0]) if np.any(mask) else None
    for name in ['elhovo','hiambouli','sliven','tryavna','tarnovo']:
        j=NAMES.index(name);hot=x[:,j]>=20;longest=streak=0
        for on in hot:streak=streak+1 if on else 0;longest=max(longest,streak)
        out[name]=dict(initial_x=float(initial[ids[j]]) if name in ['elhovo','hiambouli'] else 0.,first_end6=first(x[:,j]>=6),first_end20=first(hot),first_sender_qualified=first(eligible[:,j]),qualified_months=int(eligible[:,j].sum()),hot_months=int(hot.sum()),longest_hot_segment=int(longest),final_x=float(x[-1,j]),peak=float(x[:,j].max()),threshold20_note=int(sim.threshold_arrival[20][j]) if sim.threshold_arrival[20][j]>=0 else None)
    if fixed_window:assert np.array_equal(eligible[:,donor],np.arange(months)<108)
    return dict(graph_nodes=len(NAMES),actual_months=months,global_market_curve_start=start,external_market_curve=('Late blend derived from saved C96 x/delta and unchanged positive part' if late else 'Original monthly C96 I by realmarket11/10, same positive part')+'; no feedback from this small probe into saved curves',supply='External boundary donor set28 at month start for108 months then0; receiver operators and actual eligibility unchanged' if fixed_window else 'Same one-time donor initial x22.701/f0 and receiver x19.124/f0; no further injections, donor life endogenous',remove_negative=remove_negative,late_candidate=late,model_fingerprint=hashlib.sha256(x.tobytes()+eligible.tobytes()+np.array([r[3] for r in rows]).tobytes()+str(sim.U).encode()+json.dumps(run.ledger).encode()).hexdigest(),scope='Conditional real-edge FIFO/private-reaction probe, not exact old monthly location replay or whole-world causal attribution. Initial receiver below20 is quantized annual observation; others0 are declared fixture conditions.',nodes=out)

def main():
    folder=ROOT/'docs/design/obsession/experiments/market_late_bridge';folder.mkdir(exist_ok=True);cases=[]
    for fixed in [True,False]:
        for remove in [False,True]:
            row=one_case(fixed,remove);cases.append(row);(folder/'bridge_probe_evidence.json').write_text(json.dumps(dict(cases=cases,complete=len(cases)==4),ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(row,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
