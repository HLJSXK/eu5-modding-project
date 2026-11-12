"""Read-only monthly coffee accounting at source, Lisbon and London neighborhoods."""
from pathlib import Path
from copy import deepcopy
import gzip,json,hashlib,time
import numpy as np
from .single_wave_fit import SingleWaveExperiment
from . import experiment as runtime
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'tmp/obsession_parameter_p008_T010_e002_20261111'
OUT=ROOT/'tmp/obsession_local_causal_trace_20261111'
CENTERS=[7348,2708,381]
FIELDS='start_x start_f pre_x pre_f react_x react_f affinity policy B B_tea B_wine ban pos weak fatigue_loss barrier_loss cutoff end_x end_f external_delta serve_count serve_order serve_p serve_A serve_B internal source adj serve_delta write_adjust open_market'.split()

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')

def main():
    if (OUT/'trace.npz').exists():raise RuntimeError('Completed trace exists; never overwrite it')
    parent=read(SOURCE/'manifest.json');reference=read(SOURCE/'result.json');exp=SingleWaveExperiment(OUT)
    exp.config=deepcopy(parent['actual_config']);exp.frozen_hash=reference['frozen_hash']
    assert exp.runtime_hash==parent['runtime_hash'] and exp.timeline('R',0,True).hash==reference['world_hash']
    g=exp.graph;neighborhoods={c:sorted({c}|set(g.incoming[c])|{u for v in g.incoming[c] for u in g.incoming[v]}) for c in CENTERS}
    ids=sorted(set().union(*map(set,neighborhoods.values())));ix={v:j for j,v in enumerate(ids)}
    hidden=set(json.loads(gzip.decompress((ROOT/'docs/design/obsession/experiments/parameter_tuning/replay/coffee.json.gz').read_bytes()))['masked_nodes'])
    assert not (set(ids)|{u for v in ids for u in g.incoming[v]})&hidden
    edge=[(v,u) for v in ids for u in g.incoming[v]];edgeids={v:[k for k,(w,u) in enumerate(edge) if w==v] for v in ids}
    a={k:np.zeros((6000,len(ids)),dtype=np.float64) for k in FIELDS};a['serve_order'][:]=-1
    edge_x=np.full((6000,len(edge)),np.nan);edge_input=np.zeros_like(edge_x);events=[];captured=[];maxerr={'reaction':0.,'serve':0.,'monthly':0.}
    raw=Path(__file__).read_bytes();write(OUT/'recorder_source.json',dict(sha256=hashlib.sha256(raw).hexdigest(),source=raw.decode('utf-8')))
    meta=dict(format='obsession.local-coffee-trace/1',fields=FIELDS,ids=ids,names={str(v):g.names[v] for v in ids},neighbors={str(v):list(g.incoming[v]) for v in ids},centers=CENTERS,neighborhoods=neighborhoods,edges=edge,actual_config=exp.config,runtime_hash=exp.runtime_hash,world_hash=reference['world_hash'],graph_hash=exp.graph_hash,recorder_sha256=hashlib.sha256(raw).hexdigest(),privacy='Coffee target nodes and edge boundaries are all unmasked. B_tea is an already-aggregated coefficient used by coffee; no hidden tea location values are inspected.')
    write(OUT/'manifest.json',meta)
    original=runtime.StructuralRun
    def construct(*args,**kwargs):
        run=original(*args,**kwargs);captured.append(run);s=run.sims['coffee'];cfg=run.config;profile=cfg['profiles']['coffee'];month_order=[0]
        def coeff(v):
            c=int(run.state.owner[v]);aff=profile.get('affinity',1.)*profile.get('religion_group',{}).get(run.state.religion_group[v],1.)*profile.get('culture',{}).get(run.state.culture[v],1.);policy=run.multiplier('coffee',c,s.t)
            rival=float(run.sims['tea'].shared_country[c]) if c>=0 else 0.;wine=run.wine_background(v);k=cfg['params']['preemption'];bt=k*max(0.,rival-20.) if c>=0 else 0.;bw=k*max(0.,wine-20.) if c>=0 else 0.;B=run.preemption_load('coffee',v)
            assert abs(B-max(bt,bw))<1e-12
            ban=max((e.get('decay_scale',1.) for e in run.effects.get(('coffee',c),()) if e.get('policy')=='P3'),default=1.)
            return aff,policy,B,bt,bw,ban
        begin=s.begin_month
        def begin_obs():
            t=s.t;a['start_x'][t]=s.x[ids];a['start_f'][t]=s.fatigue[ids];month_order[0]=0
            return begin()
        s.begin_month=begin_obs
        inject=s.inject
        def inject_obs(v,amount,kind,source=None):
            if v not in ix:return inject(v,amount,kind,source)
            t=s.t;j=ix[v];old=float(s.x[v]);f=float(s.fatigue[v]);before=int(s.threshold_arrival[20][v]);co=coeff(v);accepted=inject(v,amount,kind,source);delta=float(s.x[v]-old);a['external_delta'][t,j]+=delta
            events.append(dict(month=t,node=v,kind=kind,requested=amount,accepted=accepted,delta=delta,old_x=old,new_x=float(s.x[v]),f=f,B=co[2],B_tea=co[3],B_wine=co[4],first20_before=before,source=source))
            return accepted
        s.inject=inject_obs
        reaction=s.local_reaction
        def reaction_obs():
            t=s.t;old=s.x[ids].copy();f=s.fatigue[ids].copy();a['pre_x'][t]=old;a['pre_f'][t]=f
            co=np.array([coeff(v) for v in ids]);aff,policy,B,bt,bw,ban=co.T
            for k,val in [('affinity',aff),('policy',policy),('B',B),('B_tea',bt),('B_wine',bw),('ban',ban)]:a[k][t]=val
            z=old/100;ff=f.copy();h=cfg['fixed']['local_excitable_h'];T=cfg['fixed']['local_excitable_T'];eps=cfg['fixed']['local_excitable_eps'];A=aff*policy/(1+B)
            for _ in range(round(1/h)):
                gg=z*(1-z)*(z-T);pos=A*np.maximum(gg,0)*100;weak=ban*np.minimum(gg,0)*100;fat=-ban*ff*z*100;bar=-ban*B*z
                for key,val in [('pos',pos),('weak',weak),('fatigue_loss',fat),('barrier_loss',bar)]:a[key][t]+=h*val
                z,ff=z+h*(pos+weak+fat+bar)/100,ff+h*eps*(z-ff)
            reaction();a['react_x'][t]=s.x[ids];a['react_f'][t]=s.fatigue[ids]
            residual=s.x[ids]-z*100;a['cutoff'][t]=residual
            err=float(np.max(np.abs(residual[np.abs(z*100)>=s.P.eps]))) if np.any(np.abs(z*100)>=s.P.eps) else 0.;maxerr['reaction']=max(maxerr['reaction'],err);assert err<1e-10
        s.local_reaction=reaction_obs
        terms=s.local_terms
        def terms_obs(v,p,retention,old=None):
            result=terms(v,p,retention,old)
            if v in ix:
                t=s.t;j=ix[v];pp,rr,internal=result;co=coeff(v);a['serve_p'][t,j]=pp;a['serve_A'][t,j]=co[0]*co[1]/(1+co[2]);a['serve_B'][t,j]=co[2];a['internal'][t,j]+=internal
                m=int(run.state.market[v]);a['open_market'][t,j]=float(s.shared_open_market[m]) if m>=0 else 0.
                source=float(s.sources.get(v,0.));a['source'][t,j]+=source
                for k in edgeids[v]:
                    u=edge[k][1];value=float(s.x[u]);edge_x[t,k]=value;contribution=pp*value*(s.w[v][list(g.incoming[v]).index(u)] if s.w else 1.);edge_input[t,k]=contribution;a['adj'][t,j]+=contribution
            return result
        s.local_terms=terms_obs
        serve=s._serve
        def serve_obs(t):
            v=s.head
            if v not in ix:return serve(t)
            j=ix[v];old=float(s.x[v]);a['serve_count'][t,j]+=1;assert a['serve_count'][t,j]==1;a['serve_order'][t,j]=month_order[0];month_order[0]+=1
            answer=serve(t);delta=float(s.x[v]-old);a['serve_delta'][t,j]+=delta;a['write_adjust'][t,j]=delta-a['internal'][t,j]-a['source'][t,j]-a['adj'][t,j]
            y=old+a['internal'][t,j]+a['source'][t,j]
            for k in edgeids[v]:y+=edge_input[t,k]
            y=min(100.,y);y=0. if y<s.P.eps else y;expected=y if abs(y-old)>s.P.delta or (y==0 and old!=0) else old
            err=abs(float(s.x[v])-expected);maxerr['serve']=max(maxerr['serve'],err);assert err<1e-10
            return answer
        s._serve=serve_obs
        finish=s._finish_month
        def finish_obs(*args):
            t=s.t;finish(*args);a['end_x'][t]=s.x[ids];a['end_f'][t]=s.fatigue[ids]
            residual=a['end_x'][t]-a['start_x'][t]-a['external_delta'][t]-(a['react_x'][t]-a['pre_x'][t])-a['serve_delta'][t];err=float(np.max(np.abs(residual)));maxerr['monthly']=max(maxerr['monthly'],err);assert err<1e-9
        s._finish_month=finish_obs
        meta['country_names']=run.timeline.country_names;meta['market_names']=run.timeline.market_names
        return run
    runtime.StructuralRun=construct;start=time.perf_counter()
    def progress(month,run):
        print(f'month={month} elapsed={time.perf_counter()-start:.1f}s',flush=True);write(OUT/'progress.json',dict(month=month,elapsed_seconds=time.perf_counter()-start))
    try:result=exp.one('R','S',0,params=exp.config['params'],omit_wc=True,fit_only=True,frames=0,progress=progress)
    finally:runtime.StructuralRun=original
    assert len(captured)==1,'Namespace already cached'
    result['budget_pass']=not bool(result['overruns']);result['diagnostic_reaction_overrun']=True
    ignored={'elapsed_seconds','cache_file','code_snapshot'};assert set(result)==set(reference);different=[k for k in result if k not in ignored and result[k]!=reference[k]];assert not different,different
    write(OUT/'result.json',result);write(OUT/'manifest.json',meta);write(OUT/'events.json',events)
    np.savez_compressed(OUT/'trace.npz',**a,edge_x=edge_x,edge_input=edge_input)
    write(OUT/'validation.json',dict(summary_match=True,ignored_metadata=sorted(ignored),closure_max_abs_error=maxerr,nodes=len(ids),months=6000,events=len(events),trace_sha256=hashlib.sha256((OUT/'trace.npz').read_bytes()).hexdigest()))
    print('complete',maxerr,flush=True)
if __name__=='__main__':main()
