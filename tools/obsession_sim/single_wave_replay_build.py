from pathlib import Path
import json
from tools.obsession_sim.single_wave_fit import SingleWaveExperiment, current
root=Path(__file__).resolve().parents[2]
p=json.loads((root/'docs/design/obsession/experiments/single_wave_fit_protocol.json').read_text())
e=SingleWaveExperiment(root/'tmp/obsession_single_wave_playback_20261111')
current(e,p)
d=json.loads((root/'docs/design/obsession/experiments/single_wave_fit_diagnostics.json').read_text())
r=e.one('R','S',0,params=d['params'],omit_wc=True,fit_only=True,frames=12,progress=lambda month, run: print(month,flush=True) if month % 120 == 0 else None)
assert r['seed']==0 and r['identity']['fit_only'] and r['frozen_hash']==p['frozen_hash']
(root/'tmp/obsession_single_wave_playback_20261111/binding.json').write_text(json.dumps({'fit_only':True,'seed':0,'mode':'S','world':'R','frozen_hash':r['frozen_hash'],'runtime_hash':p['runtime_hash'],'params':d['params']}),encoding='utf-8')
print(r['replays'])
