"""Input-dose-only counterfactual of the frozen local-excitable v2 experiment."""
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
OUT=ROOT/'tmp/obsession_local_excitable_input4x_20261111'

def main():
    parent_dir=ROOT/'tmp/obsession_local_excitable_v2_20261111'
    parent=json.loads((parent_dir/'manifest.json').read_text(encoding='utf-8'))
    source=json.loads((parent_dir/'result.json').read_text(encoding='utf-8'))
    runtime=code_bundle()['runtime_hash'];assert runtime==parent['runtime_hash']
    exp=SingleWaveExperiment(OUT);assert exp.graph_hash==parent['graph_hash']
    exp.config=deepcopy(parent['actual_config'])
    assert exp.config['fixed']['origin_amount']==.5 and exp.config['fixed']['contact_amount']==7
    exp.config['fixed']['origin_amount']=2.
    exp.config['fixed']['contact_amount']=28.
    reverted=deepcopy(exp.config);reverted['fixed']['origin_amount']=.5;reverted['fixed']['contact_amount']=7
    assert reverted==parent['actual_config']
    exp.frozen_hash=canonical_hash({'parent':parent['frozen_hash'],'runtime':runtime,'config':exp.config})
    OUT.mkdir(parents=True,exist_ok=True)
    manifest={'format':'obsession.local-excitable-input-dose/1','parent_local_excitable_hash':parent['frozen_hash'],'runtime_hash':runtime,'frozen_hash':exp.frozen_hash,'graph_hash':exp.graph_hash,'actual_config':exp.config,'difference':{'fixed.origin_amount':[.5,2.],'fixed.contact_amount':[7.,28.]},'seed':0,'fit_only':True,'omit_wc':True,'refitted':False,'time_assumption':parent['time_assumption'],'storage_tradeoff':parent['storage_tradeoff'],'cost_policy':parent['cost_policy']}
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    result=exp.one('R','S',0,params=source['params'],omit_wc=True,fit_only=True,frames=12,progress=lambda month,run:print(month,flush=True) if month%120==0 else None)
    result['budget_pass']=not bool(result['overruns']);result['diagnostic_reaction_overrun']=True
    (OUT/'result.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
    print(result['replays'])

if __name__=='__main__':
    main()
