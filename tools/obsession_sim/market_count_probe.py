"""Run a bounded input/integration probe of the registered market-count candidate."""
from pathlib import Path
from copy import deepcopy
import argparse
import hashlib
import json
import shutil
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from .experiment import code_bundle
from .single_wave_fit import SingleWaveExperiment
from .worlds import canonical_hash
ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT/'docs/design/obsession/experiments/market_hot_count/protocol.json'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def candidate(protocol, *, identity_only=False):
    if identity_only:raise ValueError('Historical registration identity-only API retired; test-only control receipts are not original full-result/bundle blobs. Use current latest own-input maintenance.')
    from .retained_history import retained_run
    parent = retained_run(Path(protocol['parent_run']).name) if identity_only else ROOT/protocol['parent_run']
    if not parent.exists():raise ValueError('Historical full parent retired; only current own-input maintenance is supported')
    manifest = parent/'run_started.json'
    if sha(manifest) != protocol['parent_manifest_sha256'] or sha(parent/'result.json') != protocol['parent_result_sha256']:
        raise ValueError('Parent scientific identity changed')
    config_path = ROOT/protocol['config_file']
    if sha(config_path) != protocol['config_sha256']:
        raise ValueError('Candidate configuration changed')
    config = read(config_path); restored = deepcopy(config)
    if protocol.get('version')=='spread-slowdown080/1':
        changes={'params.p':[.003,.0024],'fixed.coffee_any_hot_J':[.18,.144],
                 'params.lambda_contact':[28.18096032,22.544768256],
                 'params.lambda_ownership':[222.72370962,178.178967696],
                 'fixed.market_phase_gain':[.20,.16]}
        if protocol.get('change') != changes:raise ValueError('Only registered five-channel .8 slowdown allowed')
        for path,(before,after) in changes.items():
            section,key=path.split('.')
            if restored[section].get(key)!=after:raise ValueError('Invalid slowdown channel')
            restored[section][key]=before
    elif protocol.get('version')=='market-natural-cooling/1':
        if restored['fixed'].pop('market_natural_cooling_scale',None)!=.5 or 'market_excitable_T' in restored['fixed']:
            raise ValueError('Only natural-negative market cooling .5 from the correct half parent is allowed')
    elif protocol.get('version')=='market-threshold003/1':
        raise ValueError('T003 withdrawn: misunderstood natural cooling; not an active candidate or parent')
    elif protocol.get('version')=='market-half-contact/1':
        if restored['fixed'].pop('market_time_scale',None)!=.5 or restored['fixed'].pop('contact_market_readers',None)!={'coffee':'market_x','tea':'shared_market','tobacco':'market_x'}:
            raise ValueError('Only half-speed market with explicit coffee/tobacco xM and tea legacy contact is allowed')
    elif protocol.get('version')=='market-drive005/1':
        if restored['fixed']['market_count_per_location']!=.005:raise ValueError('Only D=.005N drive candidate allowed')
        restored['fixed']['market_count_per_location']=.003
    elif protocol.get('version')=='market-late-phase/1':
        if restored['fixed']['market_output_curve']!='phase_late_blend':raise ValueError('Late blend mode required')
        restored['fixed']['market_output_curve']='phase_bounded'
    elif protocol.get('version')=='market-bounded-phase/1':
        if restored['fixed'].pop('market_cooling_coefficient',None)!=96. or restored['fixed'].pop('market_cooling_delta_scale',None)!=.01 or restored['fixed']['market_output_curve']!='phase_bounded' or restored['fixed']['market_count_per_location']!=.003:
            raise ValueError('Only registered D.003/up.20/C96 bounded cooling candidate is allowed')
        restored['fixed']['market_output_curve']='phase_delta';restored['fixed']['market_count_per_location']=.01
    elif protocol.get('version')=='market-phase-output/1':
        if restored['fixed'].pop('market_output_curve',None)!='phase_delta' or restored['fixed'].pop('market_phase_gain',None)!=.20 or restored['fixed']['market_count_per_location']!=.01:
            raise ValueError('Only registered D.01N / I.20delta phase curve is allowed')
        restored['fixed']['market_count_per_location']=.001
    elif protocol.get('version')=='market-dynamic-state/1':
        if restored['fixed']['market_internal_mode']!='dynamic':raise ValueError('Dynamic candidate mode missing')
        restored['fixed']['market_internal_mode']='count'
    else:
        for key, expected in protocol['count_settings'].items():
            if restored['fixed'].pop(key) != expected:
                raise ValueError('Candidate count setting differs')
    if restored != read(manifest)['config']:
        raise ValueError('Candidate changes more than count settings')
    if identity_only:
        recorded=retained_run(Path(protocol['candidate_run']).name)
        if read(recorded/'run_started.json')['runtime_hash']!=protocol['runtime_hash']:raise ValueError('Archived registered runtime differs')
        return parent,config
    if code_bundle()['runtime_hash'] != protocol['runtime_hash']:
        raise ValueError('Runtime changed; register a new protocol rather than rewriting an old run')
    return parent, config

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True)
    parser.add_argument('--months', type=int, default=2)
    args = parser.parse_args()
    if not 1 <= args.months <= 24:
        raise ValueError('Probe only: months must be 1..24; this is not a full experiment publisher')
    protocol = read(PROTOCOL); parent, config = candidate(protocol)
    out = (ROOT/args.out).resolve()
    if not out.is_relative_to(ROOT) or out == ROOT:
        raise ValueError('Output must be a fresh directory inside this worktree')
    out.mkdir(parents=True, exist_ok=False)
    graph = out/'inputs/graph/eu5_1337.json'; graph.parent.mkdir(parents=True)
    shutil.copyfile(parent/'inputs/graph/eu5_1337.json', graph)
    exp = SingleWaveExperiment(out, graph_path=graph, base_snapshot_path=parent/'inputs/R_base.json')
    bindings = parent/'inputs/world_bindings'
    if bindings.exists(): shutil.copytree(bindings, out/'inputs/world_bindings')
    exp.config = config
    exp.frozen_hash = canonical_hash(dict(parent=protocol['parent_manifest_sha256'], config=config, runtime=exp.runtime_hash))
    def write(name, value):
        (out/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    manifest = dict(protocol_sha256=sha(PROTOCOL), probe_source_sha256=sha(Path(__file__)),
                    parent_run=protocol['parent_run'], parent_manifest_sha256=protocol['parent_manifest_sha256'],
                    config=config, runtime_hash=exp.runtime_hash, graph_hash=exp.graph_hash,
                    world_hash=exp.timeline('R', 0, omit_wc=True).hash,
                    months=args.months, mode='bounded integration probe; not historical acceptance', fit_only=True)
    if manifest['graph_hash'] != read(parent/'run_started.json')['graph_hash'] or manifest['world_hash'] != read(parent/'run_started.json')['world_hash']:
        raise ValueError('Probe world/graph differs from the H.7 parent')
    write('run_started.json', manifest)
    result = exp.one('R', 'S', 0, params=config['params'], omit_wc=True, fit_only=True,
                     frames=0, end_year=1337+args.months/12)
    write('result.json', result)
    write('completed.json', dict(months=args.months, result_sha256=sha(out/'result.json'),
                                status='short integration completed; no full-run or history claim'))
    print(json.dumps(dict(out=str(out), months=args.months, runtime_hash=exp.runtime_hash,
                          elapsed_seconds=result['elapsed_seconds'], status='short probe complete'), ensure_ascii=False))

if __name__ == '__main__':
    main()
