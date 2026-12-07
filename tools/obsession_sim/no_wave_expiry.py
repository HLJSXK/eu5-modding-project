"""No commodity expiry with independent country ebb; frozen-input seed-0 diagnostic."""
from pathlib import Path
import json
import hashlib
import sys
from copy import deepcopy

if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')

from tools.obsession_sim.single_wave_fit import SingleWaveExperiment
from tools.obsession_sim.worlds import canonical_hash
from tools.obsession_sim.experiment import code_bundle
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'tmp/obsession_no_wave_expiry_20261111'

def main():
    protocol=json.loads((ROOT/'docs/design/obsession/experiments/single_wave_fit_protocol.json').read_text(encoding='utf-8'))
    diagnostics=json.loads((ROOT/'docs/design/obsession/experiments/single_wave_fit_diagnostics.json').read_text(encoding='utf-8'))
    old=json.loads((ROOT/'tmp/obsession_uniform_ebb_off_20261111/inputs/code'/ (protocol['runtime_hash']+'.json')).read_text(encoding='utf-8'))
    assert canonical_hash({k:v['sha256'] for k,v in old['files'].items()})==protocol['runtime_hash']
    new=code_bundle()
    for name,row in old['files'].items():
        assert hashlib.sha256(row['source'].encode('utf-8')).hexdigest()==row['sha256'],name
        expected=row['source']
        if name=='tools/obsession_sim/structural.py':
            expected=expected.replace('        self.uniform_ebb = bool(controller.config["fixed"].get("uniform_ebb", False))','        self.uniform_ebb = bool(controller.config["fixed"].get("uniform_ebb", False))\n        self.allow_wave_reopen = bool(controller.config["fixed"].get("allow_wave_reopen", not self.uniform_ebb))')
            expected=expected.replace('if self.uniform_ebb and self.wave_start is not None:', 'if not self.allow_wave_reopen and self.wave_start is not None:').replace('while self.renew_cursor < self.ng and not self.uniform_ebb:', 'while self.renew_cursor < self.ng and self.allow_wave_reopen:')
        if name=='tools/obsession_sim/structural.py':
            expected=expected.replace('if self.wave_end is not None and self.t < self.wave_end:', 'if self.spreading and self.wave_start is not None:').replace('self.wave_end = self.t + months', 'self.wave_end = None if fixed.get("disable_wave_expiry", False) else self.t + months')
        if name=='tools/obsession_sim/acceptance.py':
            expected=expected.replace('wave_years=max((b-a)/12', 'wave_years=max(((run.end if b is None else b)-a)/12').replace('overruns=run.overruns, wave_years=', 'overruns=run.overruns, wave_duration_censored=any(b is None for s in run.sims.values() for a,b in s.waves), wave_years=')
        assert new['files'][name]['source'].replace('\r\n','\n')==expected.replace('\r\n','\n'),name
    exp=SingleWaveExperiment(OUT)
    assert exp.frozen_hash==protocol['frozen_hash'] and exp.graph_hash==protocol['graph_hash']
    baseline=deepcopy(exp.config)
    exp.config['fixed'].update(uniform_ebb=False,allow_wave_reopen=False,disable_wave_expiry=True)
    overlay={'fixed.uniform_ebb':False,'fixed.allow_wave_reopen':False,'fixed.disable_wave_expiry':True}
    exp.frozen_hash=canonical_hash({'parent_frozen_hash':protocol['frozen_hash'],'overlay':overlay,'config':exp.config,'runtime_hash':exp.runtime_hash})
    OUT.mkdir(parents=True,exist_ok=True)
    actual=deepcopy(exp.config);actual['params'].update(diagnostics['params']);actual.update(disabled_rules=[],rollbacks=[])
    parent=json.loads((ROOT/'tmp/obsession_single_wave_country_ebb_20261111/manifest.json').read_text(encoding='utf-8'))
    comparison=deepcopy(actual);comparison['fixed'].pop('disable_wave_expiry')
    assert comparison==parent['actual_config']
    manifest={'parent_country_ebb_hash':parent['frozen_hash'],'difference_from_country_ebb':{'fixed.disable_wave_expiry':True},'format':'obsession.no-wave-expiry/1','parent_frozen_hash':protocol['frozen_hash'],'parent_runtime_hash':protocol['runtime_hash'],'runtime_hash':exp.runtime_hash,'frozen_hash':exp.frozen_hash,'graph_hash':exp.graph_hash,'overlay':overlay,'actual_config':actual,'fit_only':True,'omit_wc':True,'seed':0,'refitted':False}
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    result=exp.one('R','S',0,params=diagnostics['params'],omit_wc=True,fit_only=True,frames=12,progress=lambda month,run:print(month,flush=True) if month%120==0 else None)
    (OUT/'result.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
    print(result['replays'])

if __name__=='__main__':
    main()
