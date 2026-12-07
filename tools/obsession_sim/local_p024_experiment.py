"""Single authorized p=.024 global counterfactual; no fitting or other changes."""
from pathlib import Path
from copy import deepcopy
import json
import sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .single_wave_fit import SingleWaveExperiment
from .experiment import code_bundle
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'tmp/obsession_local_input4x_p024_20261111'

def main():
    folder=ROOT/'tmp/obsession_local_excitable_input4x_20261111'
    parent=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    source=json.loads((folder/'result.json').read_text(encoding='utf-8'))
    runtime=code_bundle()['runtime_hash'];assert runtime==parent['runtime_hash']
    exp=SingleWaveExperiment(OUT);assert exp.graph_hash==parent['graph_hash']
    exp.config=deepcopy(parent['actual_config']);oldp=exp.config['params']['p'];assert oldp==.00479473
    exp.config['params']['p']=.024
    reverted=deepcopy(exp.config);reverted['params']['p']=oldp;assert reverted==parent['actual_config']
    exp.frozen_hash=canonical_hash({'parent':parent['frozen_hash'],'runtime':runtime,'actual_config':exp.config})
    OUT.mkdir(parents=True,exist_ok=True)
    manifest={'format':'obsession.input4x-p024/1','parent_input4x_hash':parent['frozen_hash'],'runtime_hash':runtime,'frozen_hash':exp.frozen_hash,'graph_hash':exp.graph_hash,'actual_config':exp.config,'difference':{'params.p':[oldp,.024]},'seed':0,'fit_only':True,'omit_wc':True,'refitted':False,'cost_policy':parent['cost_policy'],'storage_tradeoff':parent['storage_tradeoff'],'time_assumption':parent['time_assumption']}
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    params=deepcopy(source['params']);params['p']=.024
    result=exp.one('R','S',0,params=params,omit_wc=True,fit_only=True,frames=12,progress=lambda month,run:print(month,flush=True) if month%120==0 else None)
    result['budget_pass']=not bool(result['overruns']);result['diagnostic_reaction_overrun']=True
    (OUT/'result.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8');print(result['replays'])

if __name__=='__main__':
    main()
