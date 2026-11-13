"""Read-only current coffee-origin monthly accounting; no parameter interventions."""
from pathlib import Path
from collections import deque
import argparse, base64, gzip, hashlib, json, sys, time
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np
from .single_wave_fit import SingleWaveExperiment
from . import experiment as runtime

ROOT=Path(__file__).resolve().parents[2]
def read(path):return json.loads(path.read_text(encoding="utf-8"))
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',default='tmp/obsession_origin_front_review_20261113');parser.add_argument('--parent-run',default='tmp/obsession_unmasked_playback_20261113');args=parser.parse_args()
    out=ROOT/args.out
    if out.exists():raise RuntimeError('Fresh output directory required')
    out.mkdir(parents=True)
    parent=ROOT/args.parent_run;manifest=read(parent/'run_started.json');reference=read(parent/'result.json')
    graph_path=ROOT/'tmp/obsession_epsilon00175_full_20261112/inputs/graph/eu5_1337.json'
    exp=SingleWaveExperiment(out,graph_path=graph_path,base_snapshot_path=parent/'inputs/R_base.json');exp.config=manifest['config'];exp.frozen_hash=reference['frozen_hash']
    binding=out/'inputs/world_bindings';binding.mkdir(exist_ok=True)
    for path in (parent/'inputs/world_bindings').glob('*.json'):(binding/path.name).write_bytes(path.read_bytes())
    assert exp.runtime_hash==manifest['runtime_hash'] and exp.graph_hash==manifest['graph_hash'] and exp.timeline('R',0,True).hash==manifest['world_hash']
    g=exp.graph;origin=7348;months=1800;dist={origin:0};queue=deque([origin])
    while queue:
        v=queue.popleft()
        if dist[v]>=12:continue
        for u in g.incoming[v]:
            if u not in dist:dist[u]=dist[v]+1;queue.append(u)
    ids=sorted(set(dist)|{v for v in range(g.n) if g.attrs['area'][v] in ('north_yemen_area','south_yemen_area','hedjaz_area')});ix={v:i for i,v in enumerate(ids)}
    fields='start_x pre_x reaction_delta end_x end_f source adjacency internal serve_delta write_adjust external p affinity barrier'.split();a={k:np.zeros((months,len(ids))) for k in fields};first={str(v):{} for v in ids};events=[];captured=[];annual_errors={k:0. for k in ['x','fatigue','owner','stage']};relay_error=0.;closure_error=0.
    annual=json.loads(gzip.decompress((parent/'annual_coffee.json.gz').read_bytes()));annual_ix={row['month']:j for j,row in enumerate(annual['frames'])};relay=read(parent/'relay_monthly.json')['7348'];patch=[ix[v] for v in relay['nodes']]
    source=Path(__file__).read_bytes();meta=dict(parent=str(parent.relative_to(ROOT)),months=months,origin=origin,origin_name=g.names[origin],config=exp.config,world_hash=manifest['world_hash'],graph_hash=exp.graph_hash,runtime_hash=exp.runtime_hash,recorder_sha256=hashlib.sha256(source).hexdigest(),nodes=[dict(id=v,name=g.names[v],hop=dist.get(v),area=g.attrs['area'][v],region=g.attrs['region'][v],neighbors=list(g.incoming[v])) for v in ids],fields=fields)
    write(out/'manifest.json',meta);(out/'recorder_executed.py').write_bytes(source);original=runtime.StructuralRun
    def construct(*args,**kwargs):
        kwargs['end_month']=months;run=original(*args,**kwargs);captured.append(run);s=run.sims['coffee']
        begin=s.begin_month
        def begin_obs():a['start_x'][s.t]=s.x[ids];return begin()
        s.begin_month=begin_obs
        reaction=s.local_reaction
        def reaction_obs():
            t=s.t;before=s.x[ids].copy();a['pre_x'][t]=before;reaction();a['reaction_delta'][t]=s.x[ids]-before
        s.local_reaction=reaction_obs
        terms=s.local_terms
        def terms_obs(v,p,retention,old=None):
            answer=terms(v,p,retention,old)
            if v in ix:
                t=s.t;j=ix[v];pp,rr,internal=answer;a['p'][t,j]=pp;a['internal'][t,j]+=internal;a['source'][t,j]+=s.sources.get(v,0.)
                profile=run.config['profiles']['coffee'];a['affinity'][t,j]=profile.get('affinity',1.)*profile.get('religion_group',{}).get(run.state.religion_group[v],1.)*profile.get('culture',{}).get(run.state.culture[v],1.);a['barrier'][t,j]=run.preemption_load('coffee',v)
                a['adjacency'][t,j]+=sum(pp*(s.w[v][k] if s.w else 1.)*float(s.x[u]) for k,u in enumerate(s.g.incoming[v]) if s.edge_allowed(u,v))
            return answer
        s.local_terms=terms_obs;serve=s._serve
        def serve_obs(t):
            v=s.head;before=float(s.x[v]);answer=serve(t)
            if v in ix:
                j=ix[v];a['serve_delta'][t,j]+=float(s.x[v])-before;a['write_adjust'][t,j]=a['serve_delta'][t,j]-a['adjacency'][t,j]-a['internal'][t,j]-a['source'][t,j]
            return answer
        s._serve=serve_obs
        for good,sim in run.sims.items():
            inject=sim.inject
            def inject_obs(v,amount,kind,source=None,sim=sim,good=good,inject=inject):
                old=float(sim.x[v]);answer=inject(v,amount,kind,source);delta=float(sim.x[v])-old
                events.append(dict(month=int(sim.t),good=good,node=int(v),kind=kind,requested=float(amount),accepted=bool(answer),old_x=old,new_x=float(sim.x[v]),actual_delta=delta,source=source))
                if good=='coffee' and v in ix:a['external'][s.t,ix[v]]+=delta
                return answer
            sim.inject=inject_obs
        observe=run.metrics.observe
        def observer(t,r,diagnostics):
            nonlocal relay_error,closure_error
            observe(t,r,diagnostics);x=diagnostics[3]['coffee'];a['end_x'][t]=x[ids];a['end_f'][t]=s.fatigue[ids]
            closure_error=max(closure_error,float(np.max(np.abs(s.x[ids]-a['start_x'][t]-a['external'][t]-a['reaction_delta'][t]-a['serve_delta'][t]))));assert closure_error<1e-9
            relay_error=max(relay_error,float(np.max(np.abs(a['end_x'][t,patch]-relay['x'][t]))),float(np.max(np.abs(a['end_f'][t,patch]-relay['fatigue'][t]))));assert relay_error==0
            for threshold,label in [(0,'positive'),(1,'one'),(6,'excitation'),(20,'hot'),(90,'ninety'),(100,'hundred')]:
                values=x[ids]>0 if threshold==0 else x[ids]>=threshold
                for j in np.flatnonzero(values):first[str(ids[j])].setdefault(label,t)
            if t in annual_ix:
                k=annual_ix[t]
                expected=np.frombuffer(base64.b64decode(annual['x_frames'][k]['values_b64']),dtype='<u2');actual=np.rint(np.clip(x,0,100)*65535/100).astype('<u2');assert np.array_equal(expected,actual)
                expected=np.frombuffer(base64.b64decode(annual['fatigue_frames'][k]['values_b64']),dtype=np.uint8);assert np.array_equal(expected,np.rint(np.clip(s.fatigue,0,1)*255).astype(np.uint8))
                expected=np.frombuffer(base64.b64decode(annual['owner_frames'][k]['values_b64']),dtype='<i4');assert np.array_equal(expected,r.state.owner)
                stages=list(s.stage_string())
                for v in np.flatnonzero(r.state.owner<0):stages[int(v)]='a'
                assert ''.join(stages)==annual['frames'][k]['stages']
        run.metrics.observe=observer;return run
    runtime.StructuralRun=construct;started=time.perf_counter()
    def progress(t,run):print(json.dumps(dict(month=t,elapsed_seconds=time.perf_counter()-started)),flush=True)
    try:result=exp.one('R','S',0,params=exp.config['params'],omit_wc=True,fit_only=True,frames=0,progress=progress)
    finally:runtime.StructuralRun=original
    assert len(captured)==1
    expected=[e for e in read(parent/'inputs.json') if e['month']<months];assert events==expected
    old={r['id']:r for r in reference['milestones']}
    for row in result['milestones']:
        expected=old[row['id']]['simulated_month'];assert row['simulated_month']==(expected if expected is not None and expected<months else None)
    np.savez_compressed(out/'trace.npz',**a);write(out/'first_arrivals.json',first);write(out/'inputs.json',events);write(out/'result.json',result)
    write(out/'validation.json',dict(months=months,origin=captured[0].sims['coffee'].origin_node,origin_month=captured[0].sims['coffee'].origin_month,runtime_identical=True,annual_x_f_owner_stage_prefix_exact=True,annual_frames_compared=len([t for t in annual_ix if t<months]),source_first_ring_monthly_x_f_exact=relay_error==0,all_goods_input_prefix_exact=True,fit_arrival_prefix_exact=True,monthly_accounting_max_error=closure_error,elapsed_seconds=time.perf_counter()-started,trace_sha256=hashlib.sha256((out/'trace.npz').read_bytes()).hexdigest()))
    print('complete',time.perf_counter()-started,flush=True)

if __name__=='__main__':main()
