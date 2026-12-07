"""Locked full-playback reproduction of the existing all-channel J=.1517 run.

Uses epsilon_experiment's native --reproduce-run path, not historical candidate
registration. Adds only neutral selected99 observation and execution metadata.
"""
from pathlib import Path
from copy import deepcopy
import argparse,hashlib,json,sys,time
import numpy as np
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from . import epsilon_experiment as export
from . import experiment as runtime
from .adjacency_boundary_world import ROOT,PARENT,Probe,read,write,sha
SOURCE=ROOT/'tmp/adj_boundary_j01517_20261116'
DOCS=ROOT/'docs/design/obsession/experiments/adjacency_J01517_playback_20261116'


def source_identity():
    m=read(SOURCE/'run_started.json');current=read(PARENT/'run_started.json');cfg=deepcopy(m['config']);restored=deepcopy(cfg);restored['fixed']['any_hot_J']=.18
    if cfg['fixed']['any_hot_J']!=.1517 or restored!=current['config'] or cfg['disabled_rules'] or cfg['rollbacks']:raise ValueError('All-channel J-only source configuration differs')
    if (m['seed'],m['months'])!=(0,6000) or read(SOURCE/'result.json')['mode']!='S':raise ValueError('Wrong source execution')
    if sha(SOURCE/'result.json')!='8f51d7be53a83468c50ebbf1b1f557cf4076cad7575e6467191c505f23ecb4ef':raise ValueError('Source scientific result changed')
    if m['runtime_hash']!=runtime.code_hash() or any(m[k]!=current[k] for k in ('runtime_hash','world_hash','graph_hash','saved_world_inputs')):raise ValueError('Source runtime/world differs')
    if read(SOURCE/'inputs/registered_world/manifest.json')!=m['saved_world_inputs']:raise ValueError('Source own8 binding differs from original manifest')
    for name,digest in m['saved_world_inputs'].items():
        if sha(SOURCE/'inputs/registered_world'/name)!=digest:raise ValueError('Source saved input changed: '+name)
    if sha(SOURCE/'inputs/graph/eu5_1337.json')!=m['graph_hash']:raise ValueError('Source graph changed')
    return dict(source_run=str(SOURCE.relative_to(ROOT)),source_manifest_sha256=sha(SOURCE/'run_started.json'),source_result_sha256=sha(SOURCE/'result.json'),source_bundle_sha256=sha(SOURCE/'source_bundle.json'),runtime_hash=m['runtime_hash'],world_hash=m['world_hash'],graph_hash=m['graph_hash'],saved_world_inputs=m['saved_world_inputs'],base_snapshot_sha256=sha(SOURCE/'inputs/R_base.json')),cfg


def register(directory):
    identity,cfg=source_identity();directory=Path(directory)
    if directory.exists() and any(directory.iterdir()):raise ValueError('Fresh registration required')
    directory.mkdir(parents=True,exist_ok=True)
    p=dict(version='all-channel-J1517-full-playback-reproduction/1',**identity,J=.1517,months=6000,world='R',mode='S',seed=0,disabled_rules=[],fit_only=True,all_locations=True,
           change_from_current={'fixed.any_hot_J':[.18,.1517]},scope='Exact physical reproduction of completed J1517 with native full annual exports, never B/C channel ablation or parameter fitting',
           producer_files={name:sha(ROOT/'tools/obsession_sim'/name) for name in ('j1517_playback.py','epsilon_experiment.py','adjacency_boundary_world.py','registered_world.py')})
    write(directory/'protocol.json',p);return p


def validate(path):
    p=read(path);identity,cfg=source_identity()
    if p['version']!='all-channel-J1517-full-playback-reproduction/1' or any(p[k]!=v for k,v in identity.items()):raise ValueError('Wrong reproduction source binding')
    if (p['J'],p['months'],p['world'],p['mode'],p['seed'],p['disabled_rules'],p['fit_only'],p['all_locations'])!=(.1517,6000,'R','S',0,[],True,True):raise ValueError('Reproduction contract changed')
    for name,digest in p['producer_files'].items():
        if sha(ROOT/'tools/obsession_sim'/name)!=digest:raise ValueError('Registered producer source changed: '+name)
    return p,cfg


def state_hashes(run):
    from .worlds import canonical_hash
    return {g:dict(x=hashlib.sha256(s.x.tobytes()).hexdigest(),fatigue=hashlib.sha256(s.fatigue.tobytes()).hexdigest(),marker=hashlib.sha256(s.market_marker.tobytes()).hexdigest(),market_x=hashlib.sha256(s.market_x.tobytes()).hexdigest(),market_f=hashlib.sha256(s.market_fatigue.tobytes()).hexdigest(),U=int(s.U),FIFO=canonical_hash(dict(q=list(s.q),head=s.head,tail=s.tail,length=s.length)),RNG=canonical_hash(dict(contact=s.contact_rng.getstate(),ownership=s.ownership_rng.getstate(),origin=s.origin_rng.getstate()))) for g,s in run.sims.items()}


def execute(protocol_path,out,months=6000,fixture=None):
    p,cfg=validate(protocol_path);out=Path(out).resolve()
    if out.exists() and any(out.iterdir()):raise ValueError('Fresh output required')
    if months!=6000 and not 1<=months<=24:raise ValueError('Only full6000 or explicit short1..24 integration')
    if fixture is not None and months==6000:raise ValueError('No synthetic initialization in scientific full run')
    out.mkdir(parents=True,exist_ok=True);captured=[];original=runtime.StructuralRun;original_write=export.write;argv=list(sys.argv);started=time.perf_counter()
    def construct(*args,**kwargs):
        if args[2]!=cfg or kwargs.get('events')!='none' or kwargs.get('seed')!=0 or kwargs.get('disabled_events') or kwargs.get('mechanics_only'):raise ValueError('Physical all-channel policy changed')
        run=original(*args,**kwargs)
        if fixture is not None:fixture(run)
        probe=Probe(run,run.timeline.graph,months);run.selected99_probe=probe;captured.append(run);observe=run.metrics.observe
        def observed(month,r,diagnostics):observe(month,r,diagnostics);probe.observe(month,diagnostics)
        run.metrics.observe=observed;return run
    def metadata(path,value):
        if path.name=='source_bundle.json':
            for name in ('j1517_playback.py','adjacency_boundary_world.py'):
                file=ROOT/'tools/obsession_sim'/name;value['observer_source'][name]=dict(sha256=sha(file),source=file.read_text(encoding='utf-8'))
        if path.name=='run_started.json':
            value.update(playback_reproduction_protocol=str(Path(protocol_path).resolve()),playback_reproduction_protocol_sha256=sha(protocol_path),reproduction_source_result_sha256=p['source_result_sha256'],change_from_current=p['change_from_current'],production_channels='contact, ownership and market all enabled; original S mode unchanged',integration_check=months!=6000,fixture_only=fixture is not None)
        original_write(path,value)
    runtime.StructuralRun=construct;export.write=metadata
    sys.argv=['epsilon_experiment','--reproduce-run',p['source_run'],'--unmasked-playback','--months',str(months),'--out',str(out)]
    try:export.main()
    finally:runtime.StructuralRun=original;export.write=original_write;sys.argv=argv
    if len(captured)!=1:raise ValueError('Expected one native production run')
    run=captured[0];probe_out=out/'selected99';probe_out.mkdir();run.selected99_probe.save(probe_out)
    write(out/'final_state_hashes.json',state_hashes(run));write(out/'ledger.json',run.ledger)
    if sha(out/'inputs/R_base.json')!=p['base_snapshot_sha256']:raise ValueError('Native reproduced R_base archive bytes differ')
    write(out/'playback_export_complete.json',dict(completed=True,months=months,service_complete=all(s.t==months for s in run.sims.values()),fixture_only=fixture is not None,source_result_sha256=p['source_result_sha256'],protocol_sha256=sha(protocol_path),result_sha256=sha(out/'result.json'),source_bundle_sha256=sha(out/'source_bundle.json'),elapsed_seconds=time.perf_counter()-started,extra_observer='Neutral selected99 Probe; native epsilon full annual observer unchanged',files={str(f.relative_to(out)).replace('\\','/'):dict(sha256=sha(f),bytes=f.stat().st_size) for f in out.rglob('*') if f.is_file()}))
    return run


def main():
    raise RuntimeError('Historical experiment entry retired by latest-only cleanup. Use epsilon_experiment --current or --reproduce-run tmp/j1517_play_20261116 with fresh output; see handoff91. Original executed source remains in immutable latest source/code archive where applicable.')

    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--register',action='store_true');ap.add_argument('--protocol',type=Path);ap.add_argument('--integration-check',action='store_true');ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    if args.register:
        if args.protocol or args.integration_check:raise ValueError('Registration is separate')
        register(args.out);print(args.out/'protocol.json');return
    if not args.protocol:raise ValueError('Explicit reproduction protocol required')
    execute(args.protocol,args.out,2 if args.integration_check else 6000)

if __name__=='__main__':main()
