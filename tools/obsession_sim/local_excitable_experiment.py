"""Exploratory per-location excitation; never a fitted or budget-certified run."""
from pathlib import Path
from copy import deepcopy
import hashlib
import difflib
import json
import sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .single_wave_fit import SingleWaveExperiment
from .experiment import code_bundle
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'tmp/obsession_local_excitable_v2_20261111'

def main():
    parent_folder=ROOT/'tmp/obsession_no_wave_expiry_20261111'
    parent=json.loads((parent_folder/'manifest.json').read_text(encoding='utf-8'))
    parent_result=json.loads((parent_folder/'result.json').read_text(encoding='utf-8'))
    old=json.loads(Path(parent_result['code_snapshot']).read_text(encoding='utf-8'))
    assert canonical_hash({k:v['sha256'] for k,v in old['files'].items()})==parent['runtime_hash']
    new=code_bundle();changes={}
    for name,row in old['files'].items():
        assert hashlib.sha256(row['source'].encode('utf-8')).hexdigest()==row['sha256']
        if new['files'][name]['sha256']!=row['sha256']:
            changes[name]=''.join(difflib.unified_diff(row['source'].splitlines(True),new['files'][name]['source'].splitlines(True),fromfile='parent/'+name,tofile='experiment/'+name))
    added=set(new['files'])-set(old['files'])
    assert set(changes)=={'tools/obsession_sim/structural.py','tools/obsession_sim/experiment.py','tools/obsession_sim/export.py'}
    assert added=={'tools/obsession_sim/local_excitable.py'}
    exp=SingleWaveExperiment(OUT)
    assert exp.graph_hash==parent['graph_hash']
    exp.config=deepcopy(parent['actual_config'])
    overlay={'local_excitable':True,'local_excitable_T':.2,'local_excitable_eps':.002,'local_excitable_h':.5,'diagnostic_reaction_overrun':True}
    exp.config['fixed'].update(overlay)
    restored=deepcopy(exp.config)
    for key in overlay:restored['fixed'].pop(key)
    assert restored==parent['actual_config']
    exp.frozen_hash=canonical_hash({'parent':parent['frozen_hash'],'runtime':new['runtime_hash'],'actual_config':exp.config})
    OUT.mkdir(parents=True,exist_ok=True)
    manifest={'format':'obsession.local-excitable/1','parent_no_expiry_hash':parent['frozen_hash'],'parent_runtime_hash':parent['runtime_hash'],'runtime_hash':new['runtime_hash'],'frozen_hash':exp.frozen_hash,'graph_hash':exp.graph_hash,'actual_config':exp.config,'overlay':overlay,'runtime_diff':changes,'added_runtime_files':{k:new['files'][k] for k in added},'seed':0,'fit_only':True,'omit_wc':True,'refitted':False,'time_assumption':'one unit = one game month, uncalibrated','storage_tradeoff':'additional per-location fatigue; not production one-x compliant','cost_policy':'reaction fully billed in U; original spread allowance retained; overrun explicitly allowed for observation, not budget acceptance'}
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    result=exp.one('R','S',0,params=parent_result['params'],omit_wc=True,fit_only=True,frames=12,progress=lambda month,run:print(month,flush=True) if month%120==0 else None)
    result['budget_pass']=not bool(result['overruns'])
    result['diagnostic_reaction_overrun']=True
    (OUT/'result.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
    print(result['replays'])

if __name__=='__main__':
    main()
