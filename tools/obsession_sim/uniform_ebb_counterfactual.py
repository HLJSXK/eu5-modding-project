"""Seed-0 counterfactual: only disable uniform_ebb after validating frozen baseline."""
from pathlib import Path
import json
import hashlib
import sys
from copy import deepcopy

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from tools.obsession_sim.single_wave_fit import SingleWaveExperiment, current
from tools.obsession_sim.worlds import canonical_hash

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'tmp/obsession_uniform_ebb_off_20261111'

def main():
    protocol=json.loads((ROOT/'docs/design/obsession/experiments/single_wave_fit_protocol.json').read_text(encoding='utf-8'))
    diagnostics=json.loads((ROOT/'docs/design/obsession/experiments/single_wave_fit_diagnostics.json').read_text(encoding='utf-8'))
    exp=SingleWaveExperiment(OUT)
    current(exp,protocol)
    baseline=deepcopy(exp.config)
    exp.config['fixed']['uniform_ebb']=False
    restored=deepcopy(exp.config)
    restored['fixed']['uniform_ebb']=True
    assert restored==baseline and baseline['fixed']['uniform_ebb'] is True
    parent_hash=exp.frozen_hash
    exp.frozen_hash=canonical_hash({'parent_frozen_hash':parent_hash,'overlay':{'fixed.uniform_ebb':False},'effective_config':exp.config})
    OUT.mkdir(parents=True,exist_ok=True)
    manifest={'format':'obsession.uniform-ebb-counterfactual/1','parent_frozen_hash':parent_hash,'frozen_hash':exp.frozen_hash,'runtime_hash':exp.runtime_hash,'overlay':{'fixed.uniform_ebb':False},'effective_config':exp.config,'params':diagnostics['params'],'seed':0,'fit_only':True,'omit_wc':True,'mode':'S','world':'R','refitted':False}
    manifest['base_config_with_overlay']=manifest.pop('effective_config')
    manifest['actual_config']=deepcopy(exp.config)
    manifest['actual_config']['params'].update(diagnostics['params'])
    manifest['actual_config'].update(disabled_rules=[],rollbacks=[])
    manifest['graph_hash']=exp.graph_hash
    manifest['base_frozen_hash']=exp.base_frozen_hash
    manifest['source_sha256']={str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in (ROOT/'docs/design/obsession/experiments/single_wave_fit_protocol.json',ROOT/'docs/design/obsession/experiments/single_wave_fit_diagnostics.json',Path(__file__))}
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    result=exp.one('R','S',0,params=diagnostics['params'],omit_wc=True,fit_only=True,frames=12,progress=lambda month,run: print(month,flush=True) if month%120==0 else None)
    assert result['identity']['frozen']==manifest['frozen_hash'] and result['identity']['fit_only']
    (OUT/'result.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
    print(result['replays'])

if __name__=='__main__':
    main()
