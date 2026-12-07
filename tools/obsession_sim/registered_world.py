"""Byte-bound saved world inputs for new runs; never reinterpret old run identities."""
from pathlib import Path
import hashlib,json,shutil
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bind(exp,out,parent,protocol):
    spec=(protocol or {}).get('world_input_files')
    if spec:
        sources={name:(ROOT/row['source'],row['sha256']) for name,row in spec.items()}
    elif (parent/'inputs/registered_world/manifest.json').exists():
        saved=read(parent/'inputs/registered_world/manifest.json')
        if saved!=read(parent/'run_started.json').get('saved_world_inputs'):raise ValueError('Saved world manifest differs from its original run binding')
        sources={name:(parent/'inputs/registered_world'/name,digest) for name,digest in saved.items()}
    else:return None
    target=out/'inputs/registered_world';target.mkdir(parents=True,exist_ok=True);hashes={}
    for name,(source,expected) in sources.items():
        if sha(source)!=expected:raise ValueError('Registered saved-world input changed: '+name)
        destination=target/name
        if destination.exists() and sha(destination)!=expected:raise ValueError('Never overwrite a differing saved-world input')
        if source.resolve()!=destination.resolve():shutil.copyfile(source,destination)
        hashes[name]=expected
    (target/'manifest.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8')
    frozen=read(target/'frozen_manifest.json');actual={name:canonical_hash(read(target/name)) for name in frozen['files']}
    if actual!=frozen['files']:raise ValueError('Archived frozen manifest does not bind archived world/scoring inputs')
    exp.facts=read(target/'world_facts.json')['facts'];exp.priors=read(target/'world_priors.json');exp.faiths=read(target/'faith_groups.json');exp.spec=read(target/'acceptance_spec.json');exp.targets=read(target/'regional_targets.json')['targets'];exp.actual_hashes=actual;exp._timeline_cache={}
    return hashes
