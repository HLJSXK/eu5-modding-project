"""Hash-bound parameter-only run against the beta-zero p024 baseline."""
from copy import deepcopy
from pathlib import Path
import argparse
import hashlib
import json
import time
from .single_wave_fit import SingleWaveExperiment
from .experiment import code_bundle
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--p',type=float,default=.0048);parser.add_argument('--threshold',type=float,default=.08);parser.add_argument('--eps',type=float,default=.002);parser.add_argument('--out',default='tmp/obsession_parameter_p0048_T008_e002_20261111');parser.add_argument('--seed',type=int,default=0);args=parser.parse_args()
    folder=ROOT/'tmp/obsession_local_input4x_p024_20261111';parent=json.loads((folder/'manifest.json').read_text());source=json.loads((folder/'result.json').read_text());out=ROOT/args.out
    new=code_bundle();old=json.loads(Path(source['code_snapshot']).read_text())
    assert canonical_hash({k:v['sha256'] for k,v in old['files'].items()})==parent['runtime_hash']
    assert set(old['files'])==set(new['files'])
    for row in old['files'].values():
        assert hashlib.sha256(row['source'].encode('utf-8')).hexdigest()==row['sha256']
    changed={name for name,row in old['files'].items() if row['sha256']!=new['files'][name]['sha256']}
    assert changed=={'tools/obsession_sim/local_excitable.py'},changed
    # Existing beta2 code is present, but absent beta configuration follows exact beta0 path.
    exp=SingleWaveExperiment(out);assert exp.graph_hash==parent['graph_hash'];assert exp.timeline('R',args.seed,True).hash==source['world_hash'] if args.seed==0 else True
    exp.config=deepcopy(parent['actual_config']);assert 'local_rate_beta' not in exp.config['fixed']
    exp.config['params']['p']=args.p;exp.config['fixed'].update(local_excitable_T=args.threshold,local_excitable_eps=args.eps)
    differences={k:[a,b] for k,a,b in [('params.p',parent['actual_config']['params']['p'],args.p),('fixed.local_excitable_T',parent['actual_config']['fixed']['local_excitable_T'],args.threshold),('fixed.local_excitable_eps',parent['actual_config']['fixed']['local_excitable_eps'],args.eps)] if a!=b}
    reverted=deepcopy(exp.config)
    reverted['params']['p']=parent['actual_config']['params']['p']
    for key in ['local_excitable_T','local_excitable_eps']:reverted['fixed'][key]=parent['actual_config']['fixed'][key]
    assert reverted==parent['actual_config']
    exp.frozen_hash=canonical_hash({'parent':parent['frozen_hash'],'runtime':new['runtime_hash'],'actual_config':exp.config})
    out.mkdir(parents=True,exist_ok=True);manifest=dict(format='obsession.parameter-only/1',parent=parent['frozen_hash'],runtime_hash=new['runtime_hash'],graph_hash=exp.graph_hash,actual_config=exp.config,differences=differences,seed=args.seed,fit_only=True,omit_wc=True,runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),runtime_delta_from_parent=sorted(changed),budget_policy=parent['cost_policy'],storage_tradeoff=parent['storage_tradeoff'])
    runner_sources={name:{'sha256':hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),'source':(ROOT/name).read_bytes().decode('utf-8')} for name in ['tools/obsession_sim/parameter_experiment.py','tools/obsession_sim/single_wave_fit.py']}
    manifest['workflow_sha256']=runner_sources['tools/obsession_sim/single_wave_fit.py']['sha256']
    (out/'runner_sources.json').write_text(json.dumps(dict(captured='before run',files=runner_sources)),encoding='utf-8')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');start=time.perf_counter()
    def progress(month,run):
        print(f'month={month} elapsed={time.perf_counter()-start:.1f}s',flush=True)
        (out/'progress.json').write_text(json.dumps(dict(month=month,elapsed_seconds=time.perf_counter()-start)),encoding='utf-8')
    result=exp.one('R','S',args.seed,params=exp.config['params'],omit_wc=True,fit_only=True,frames=0,progress=progress)
    result['budget_pass']=not bool(result['overruns']);result['diagnostic_reaction_overrun']=True
    (out/'result.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8');print('completed',result['elapsed_seconds'],flush=True)
if __name__=='__main__':main()
