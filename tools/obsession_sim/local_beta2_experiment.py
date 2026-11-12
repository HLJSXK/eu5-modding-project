"""Authorized beta=2 local time reparameterization of the p=.024 global run."""
from pathlib import Path
from copy import deepcopy
import difflib
import hashlib
import json
import sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .single_wave_fit import SingleWaveExperiment
from .experiment import code_bundle
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'tmp/obsession_local_p024_beta2_20261111'

def main():
    folder=ROOT/'tmp/obsession_local_input4x_p024_20261111'
    parent=json.loads((folder/'manifest.json').read_text(encoding='utf-8'));source=json.loads((folder/'result.json').read_text(encoding='utf-8'))
    old=json.loads(Path(source['code_snapshot']).read_text(encoding='utf-8'));new=code_bundle()
    assert canonical_hash({k:v['sha256'] for k,v in old['files'].items()})==parent['runtime_hash']
    changed={}
    assert set(old['files'])==set(new['files'])
    for name,row in old['files'].items():
        assert hashlib.sha256(row['source'].encode('utf-8')).hexdigest()==row['sha256']
        if row['sha256']!=new['files'][name]['sha256']:
            changed[name]=''.join(difflib.unified_diff(row['source'].splitlines(True),new['files'][name]['source'].splitlines(True),fromfile='parent/'+name,tofile='beta2/'+name))
    assert set(changed)=={'tools/obsession_sim/local_excitable.py'}
    exp=SingleWaveExperiment(OUT);assert exp.graph_hash==parent['graph_hash']
    assert exp.timeline('R',0,True).hash==source['world_hash']
    exp.config=deepcopy(parent['actual_config']);assert 'local_rate_beta' not in exp.config['fixed']
    exp.config['fixed']['local_rate_beta']=2.
    reverted=deepcopy(exp.config);reverted['fixed'].pop('local_rate_beta');assert reverted==parent['actual_config']
    exp.frozen_hash=canonical_hash({'parent':parent['frozen_hash'],'runtime':new['runtime_hash'],'actual_config':exp.config})
    OUT.mkdir(parents=True,exist_ok=True)
    manifest={'format':'obsession.local-p024-beta2/1','parent_p024_hash':parent['frozen_hash'],'parent_runtime_hash':parent['runtime_hash'],'runtime_hash':new['runtime_hash'],'runtime_diff':changed,'frozen_hash':exp.frozen_hash,'graph_hash':exp.graph_hash,'world_hash':source['world_hash'],'actual_config':exp.config,'difference':{'fixed.local_rate_beta':[0.,2.]},'seed':0,'fit_only':True,'omit_wc':True,'refitted':False,'cost_policy':parent['cost_policy'],'storage_tradeoff':parent['storage_tradeoff'],'time_assumption':parent['time_assumption'],'rate_semantics':'old z each h=.5 substep gives s=1/(1+beta*max(0,(z-T)/(1-T))); s multiplies entire local dz and df; external coupling unchanged'}
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    result=exp.one('R','S',0,params=source['params'],omit_wc=True,fit_only=True,frames=12,progress=lambda month,run:print(month,flush=True) if month%120==0 else None)
    assert result['world_hash']==source['world_hash']
    result['budget_pass']=not bool(result['overruns']);result['diagnostic_reaction_overrun']=True
    (OUT/'result.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8');print(result['replays'])

if __name__=='__main__':
    main()
