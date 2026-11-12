"""Package the verified real-map replay without giant embedded HTML."""
from pathlib import Path
import gzip
import hashlib
import json
ROOT=Path(__file__).resolve().parents[2]
SITE=ROOT/'docs/design/obsession/experiments/parameter_tuning/replay'
def main():
    validation=json.loads((SITE/'validation.json').read_text(encoding='utf-8'));assert validation['summary_match']
    shared=json.loads(gzip.decompress((SITE/'map.json.gz').read_bytes()));shared['customs']={}
    for good in ('coffee','tea','tobacco'):
        p=json.loads(gzip.decompress((SITE/(good+'.json.gz')).read_bytes()))
        shared['customs'][good]={'nodes':p['custom_nodes'],'values':p['custom_values']}
        if good=='coffee':shared['coffee_origin']=p['origin']
        assert len(p['frames'])==len(p['x_frames'])==len(p['fatigue_frames'])==501
        assert all(a['month']==b['month']==c['month'] for a,b,c in zip(p['frames'],p['x_frames'],p['fatigue_frames']))
    (SITE/'map.json.gz').write_bytes(gzip.compress(json.dumps(shared,separators=(',',':')).encode('utf-8'),mtime=0))
    (SITE/'index.html').write_bytes((Path(__file__).with_name('parameter_replay.html')).read_bytes())
    validation['files']={p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in SITE.iterdir() if p.name!='validation.json'}
    validation['ui_source_sha256']=hashlib.sha256(Path(__file__).with_name('parameter_replay.html').read_bytes()).hexdigest()
    validation['builder_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (SITE/'validation.json').write_text(json.dumps(validation,indent=2),encoding='utf-8');print(SITE/'index.html');print([(p.name,p.stat().st_size) for p in SITE.iterdir()])
if __name__=='__main__':main()
