"""Registered single J.18 full trial; saved-input parent is a different mechanism."""
from pathlib import Path
from copy import deepcopy
import json,hashlib
from .experiment import code_bundle
ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def candidate(protocol, *, identity_only=False):
    if identity_only:raise ValueError('Historical registration identity-only API retired; test-only control receipts are not original full-result/bundle blobs. Use current latest own-input maintenance.')
    assert protocol['version'] in ('market-tradition-J018-full/1','atlantic-merchant-world/1') and protocol['execution']=='full6000'
    from .retained_history import retained_run
    literal=ROOT/protocol['parent_run']
    parent=retained_run(Path(protocol['parent_run']).name) if identity_only else literal
    if not identity_only and not literal.exists():raise ValueError('Historical full protocol parent retired; use latest --current or --reproduce-run own-input maintenance, not old full protocols')
    m=read(parent/'run_started.json')
    for file,key in [('run_started.json','parent_manifest_sha256'),('result.json','parent_result_sha256'),('source_bundle.json','parent_source_bundle_sha256')]:
        if sha(parent/file)!=protocol[key]:raise ValueError('Saved input parent identity changed')
    config_path=ROOT/protocol['config_file'];control_path=ROOT/protocol['mechanics_config_file']
    if sha(config_path)!=protocol['config_sha256'] or sha(control_path)!=protocol['mechanics_config_sha256']:raise ValueError('Registered configuration changed')
    cfg=read(config_path);restored=deepcopy(cfg)
    if protocol['version']=='atlantic-merchant-world/1':
        if cfg!=read(control_path) or cfg!=m['config']:raise ValueError('Parameter changes beyond the registered world repair are forbidden')
        for name,row in protocol['world_input_files'].items():
            if sha(ROOT/row['source'])!=row['sha256']:raise ValueError('Registered world input changed: '+name)
    else:
        if protocol['change']!={'fixed.any_hot_J':[.144,.18]} or restored['fixed']['any_hot_J']!=.18:raise ValueError('Only single J.18 candidate permitted')
        restored['fixed']['any_hot_J']=.144
        if restored!=read(control_path):raise ValueError('Candidate changes beyond J')
    if identity_only:
        # Metadata inspection executes no archived operator and claims no full replay.
        recorded=retained_run(Path(protocol['candidate_run']).name)
        archive=read(recorded/'source_bundle.json')
        if read(recorded/'run_started.json')['runtime_hash']!=protocol['runtime_hash']:raise ValueError('Registered archived runtime identity changed')
        for name,key in [('epsilon_experiment.py','observer_sha256'),('tradition_observer.py','tradition_observer_sha256')]:
            if archive['observer_source'][name]['sha256']!=protocol[key]:raise ValueError('Archived observer identity changed')
        return parent,cfg
    if code_bundle()['runtime_hash']!=protocol['runtime_hash']:raise ValueError('Physical runtime changed')
    if protocol['version']=='atlantic-merchant-world/1' and sha(ROOT/'tools/obsession_sim/registered_world.py')!=protocol['registered_world_sha256']:raise ValueError('Registered world loader changed')
    for name,key in [('epsilon_experiment.py','observer_sha256'),('tradition_observer.py','tradition_observer_sha256')]:
        if sha(ROOT/'tools/obsession_sim'/name)!=protocol[key]:raise ValueError('Registered observer changed')
    return parent,cfg
