"""Hash-bound short mechanics work entry. Never produces historical fit scores."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
import numpy as np
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .experiment import code_bundle
from .single_wave_fit import SingleWaveExperiment
from .structural import StructuralRun
from .worlds import foreign_merchants,canonical_hash
ROOT=Path(__file__).resolve().parents[2]
DEFAULT='docs/design/obsession/experiments/full_fatigue_receiving/protocol.json'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--protocol',default=DEFAULT);ap.add_argument('--months',type=int,default=2);ap.add_argument('--out',required=True);ap.add_argument('--integration-fixture',action='store_true');args=ap.parse_args()
    if not 1<=args.months<=24:raise ValueError('Mechanics entry is bounded to1..24 months; no historical fitting')
    protocol_path=ROOT/args.protocol;p=read(protocol_path);parent=ROOT/p['parent_run'];m=read(parent/'run_started.json');cfg=read(ROOT/p['config_file'])
    assert p['version']=='full-fatigue-receiving/1' and sha(parent/'run_started.json')==p['parent_manifest_sha256'] and sha(parent/'result.json')==p['parent_result_sha256']
    assert sha(ROOT/p['config_file'])==p['config_sha256'] and code_bundle()['runtime_hash']==p['runtime_hash'] and sha(Path(__file__))==p['runner_sha256']
    working=read(ROOT/'docs/design/obsession/experiments/current_working_baseline.json')
    if args.protocol==DEFAULT and working.get('mechanics_protocol'):
        assert working['mechanics_protocol']==DEFAULT and read(ROOT/'docs/design/obsession/experiments/current_working_config.json')==cfg, 'Working configuration differs from registered mechanics protocol; register the change explicitly'
    out=(ROOT/args.out).resolve()
    if not out.is_relative_to(ROOT) or out.exists():raise ValueError('Use a fresh output directory inside this worktree')
    out.mkdir();graph=out/'inputs/graph/eu5_1337.json';graph.parent.mkdir(parents=True);shutil.copyfile(parent/'inputs/graph/eu5_1337.json',graph)
    exp=SingleWaveExperiment(out,mechanics_only=True,graph_path=graph,base_snapshot_path=parent/'inputs/R_base.json')
    bindings=parent/'inputs/world_bindings'
    if bindings.exists():shutil.copytree(bindings,out/'inputs/world_bindings',dirs_exist_ok=True)
    timeline=exp.timeline('R',0,True)
    assert timeline.hash==m['world_hash'] and exp.graph_hash==m['graph_hash']
    run=StructuralRun(exp.graph,timeline,cfg,exp.spec,events='none',end_month=args.months,seed=0,mechanics_only=True)
    interventions=[]
    if args.integration_fixture:
        # Explicit interventions exercise real saved graph/scheduling, not an historical trajectory.
        class Always:
            def random(self):return 0.
        tea=run.sims['tea'];choice=None
        for j in np.flatnonzero(tea.origin_market_mask):
            rec=run.state.markets[j]
            residents=foreign_merchants(run.state,int(j))
            if any(c in run.state.capitals and run.state.market[run.state.capitals[c]]!=j and run.state.owner[rec['center']]!=c for c in residents):choice=int(j);break
        if choice is None:
            # No origin residency exists at1337. This synthetic link is declared,
            # not substituted into the saved parent or claimed as history.
            choice=next(int(j) for j in np.flatnonzero(tea.origin_market_mask) if run.state.markets[j]['center']>=0 and run.state.owner[run.state.markets[j]['center']]>=0)
            resident=next(c for c,cap in run.state.capitals.items() if not tea.origin_node_mask[cap] and run.state.owner[run.state.markets[choice]['center']]!=c)
            run.state.markets[choice]['merchants'][resident]=1.
            interventions.append(dict(kind='synthetic_residency_fixture_only',share=1.,source_market=timeline.market_names[choice],resident_country=timeline.country_names[resident],recipient_node=exp.graph.names[run.state.capitals[resident]]))
        tea.contact_rng=Always();interventions.append(dict(good='tea',kind='force_successful_contact_draw',origin_market=timeline.market_names[choice]))
        coffee=run.sims['coffee'];ordinary=int(np.flatnonzero(~coffee.origin_market_mask)[0]);coffee.market_x[ordinary]=20.;coffee.market_fatigue[ordinary]=.112;coffee.open_wave('fixture')
        interventions.append(dict(good='coffee',kind='ordinary_market_at_threshold',market=timeline.market_names[ordinary],x=20.,f=.112))
    manifest=dict(mechanics_only=True,reproduction=False,historical_scores_produced=False,integration_fixture=args.integration_fixture,interventions=interventions,fixture_modified_world_hash=canonical_hash(dict(owner=run.state.owner.tolist(),market=run.state.market.tolist(),merchants=[rec['merchants'] for rec in run.state.markets],good_states={g:dict(x=s.x.tolist(),f=s.fatigue.tolist(),market_x=s.market_x.tolist(),market_f=s.market_fatigue.tolist(),marker=s.market_marker.tolist()) for g,s in run.sims.items()})) if args.integration_fixture else None,saved_R_base_sha256=sha(parent/'inputs/R_base.json'),months=args.months,seed=0,parent_run=p['parent_run'],parent_manifest_sha256=p['parent_manifest_sha256'],parent_result_sha256=p['parent_result_sha256'],world_hash=timeline.hash,graph_hash=exp.graph_hash,runtime_hash=exp.runtime_hash,config=cfg,protocol_sha256=sha(protocol_path),source_bundle_sha256=None)
    write(out/'source_bundle.json',dict(**code_bundle(),runner=dict(sha256=sha(Path(__file__)),source=Path(__file__).read_bytes().decode('utf-8'))));manifest['source_bundle_sha256']=sha(out/'source_bundle.json');write(out/'run_started.json',manifest)
    arrays={};transitions=[];previous={g:s.market_marker.copy() for g,s in run.sims.items()}
    for good,sim in run.sims.items():
        arrays[good]={k:[] for k in ['month','x','f','market_x','market_f','marker','initial_origin_nodes','N','I','offered_D','actual_D','owner','market']}
        original=sim.serve_month
        def observe(s=sim,g=good,serve=original):
            month=s.t;result=serve()
            assert np.all(s.x[s.origin_node_mask]==0) and np.all(s.fatigue[s.origin_node_mask]==1)
            assert np.all(s.market_x[s.origin_market_mask]==0) and np.all(s.market_fatigue[s.origin_market_mask]==1) and np.all(s.market_marker[s.origin_market_mask])
            for j in np.flatnonzero(s.market_marker&~previous[g]):transitions.append(dict(good=g,month=s.t-1,market=timeline.market_names[j]))
            previous[g]=s.market_marker.copy()
            for k,v in dict(month=month,x=s.effective_values(0,s.n),f=s.fatigue,market_x=s.market_x,market_f=s.market_fatigue,marker=s.market_marker,initial_origin_nodes=s.origin_node_mask,N=s.market_hot_count,I=s.market_strength,offered_D=s.market_drive,actual_D=s.market_actual_drive,owner=run.state.owner,market=run.state.market).items():arrays[g][k].append(np.array(v,copy=True))
            return result
        sim.serve_month=observe
    run.run()
    assert all(s.t==args.months for s in run.sims.values())
    assert all(len(v)==args.months for fields in arrays.values() for v in fields.values())
    assert all(fields['month']==list(range(args.months)) for fields in arrays.values())
    assert all(len({t for t,_,_ in s.calendar_service_audit})==len(s.calendar_service_audit) and all(0<=t<args.months for t,_,_ in s.calendar_service_audit) for s in run.sims.values())
    np.savez_compressed(out/'mechanics_monthly.npz',**{g+'_'+k:np.array(v) for g,fields in arrays.items() for k,v in fields.items()})
    write(out/'mechanics_metadata.json',dict(origin_market_ids=cfg['origin_markets'],market_names=timeline.market_names,node_names=exp.graph.names,custom_nodes=[],marker_semantics='per-good stable market ID; origin true at start; ordinary latched after market snapshot x>=20; never intensity proxy',origin_semantics='opening members and markets x0/f1 only; static metadata, no identity lock or membership resets; general full-fatigue receiving gate applies everywhere',I_semantics='offered market output before location receiving gate, not accepted input',D_semantics='offered nominal calendar drive; actual_D is accepted after reaction/clamp/full-fatigue gate',ordinary_marker_transitions=transitions,any_hot={g:dict(J=s.any_hot_J,enabled=s.any_hot_adjacency,audit=s.any_hot_audit) for g,s in run.sims.items()},contact_records=run.contact_signal_diagnostics))
    if args.integration_fixture:
        assert transitions and any(row['accepted'] and row['actual_delta']>0 and any(x==0 for x in row['source_market_x']) for row in run.contact_signal_diagnostics)
    write(out/'completed.json',dict(mechanics_only=True,reproduction=False,months=args.months,no_historical_scores=True,calendar_complete=all(a==b for s in run.sims.values() for _,a,b in s.calendar_service_audit),ordinary_marker_transitions=len(transitions),contact_records=len(run.contact_signal_diagnostics),state_sha256=sha(out/'mechanics_monthly.npz'),manifest=manifest));print(json.dumps(read(out/'completed.json')|{'manifest':'run_started.json'},ensure_ascii=False))
if __name__=='__main__':main()
