"""Read-only annual recording of the selected real-map parameter run.

No simulator source or dynamics are changed. The original Experiment.one runs
with frames=0; a post-month observer records masked display data only.
"""
from pathlib import Path
from copy import deepcopy
import argparse
import base64
import gzip
import hashlib
import json
import sys
import time
import numpy as np
from .single_wave_fit import SingleWaveExperiment
from . import experiment as runtime
from .metrics import resolve_nodes
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'tmp/obsession_parameter_p008_T010_e002_20261111'
OUT=ROOT/'tmp/obsession_parameter_p008_T010_replay_20261111'
SITE=ROOT/'docs/design/obsession/experiments/parameter_tuning/replay'
GOODS=('coffee','tea','tobacco')

def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def compressed(path,data):path.write_bytes(gzip.compress(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode('utf-8'),mtime=0))

def record():
    parent=read(SOURCE/'manifest.json');reference=read(SOURCE/'result.json')
    exp=SingleWaveExperiment(OUT);exp.config=deepcopy(parent['actual_config']);exp.frozen_hash=reference['frozen_hash']
    assert exp.runtime_hash==parent['runtime_hash'] and exp.graph_hash==parent['graph_hash']
    assert exp.timeline('R',0,True).hash==reference['world_hash']
    SITE.mkdir(parents=True,exist_ok=True)
    recorder=Path(__file__).read_bytes()
    write(OUT/'recorder_source.json',dict(sha256=hashlib.sha256(recorder).hexdigest(),source=recorder.decode('utf-8')))
    write(OUT/'manifest.json',dict(format='obsession.parameter-replay/1',source_manifest_sha256=hashlib.sha256((SOURCE/'manifest.json').read_bytes()).hexdigest(),actual_config=exp.config,runtime_hash=exp.runtime_hash,graph_hash=exp.graph_hash,world_hash=reference['world_hash'],recorder_sha256=hashlib.sha256(recorder).hexdigest(),seed=0,fit_only=True,omit_wc=True,frames_every=12,x_encoding='uint16 little endian; x = stored*100/65535; max rounding error 50/65535',note='Read-only observation after original monthly finish; no simulated U or state modifications.'))
    records={};captured=[];original=runtime.StructuralRun
    def construct(*args,**kwargs):
        run=original(*args,**kwargs);captured.append(run)
        for good,sim in run.sims.items():
            hidden=set().union(*(set(resolve_nodes(exp.graph,row)) for row in exp.targets if row['split']=='holdout' and row['good']==good))
            hidden_ids=np.array(sorted(hidden),dtype=int)
            row=dict(frames=[],x_frames=[],fatigue_frames=[],masked_nodes=sorted(hidden),custom_nodes=sorted(sim.zones),custom_values={str(v):value for v,value in sim.zones.items()},nodes=sim.n,x_step=100/65535)
            records[good]=row
            def capture(month,s=sim,data=row,masked=hidden_ids):
                x=np.asarray(s.x,dtype=float)
                assert np.all(np.isfinite(x)) and np.all((x>=0)&(x<=100))
                assert all(x[v]==value for v,value in s.zones.items())
                q=np.rint(x*65535/100).astype('<u2');q[masked]=0
                f=np.rint(np.clip(s.fatigue,0,1)*255).astype(np.uint8);f[masked]=0
                stages=list(s.stage_string())
                for v in masked:stages[int(v)]='a'
                data['frames'].append(dict(month=month,stages=''.join(stages)))
                data['x_frames'].append(dict(month=month,values_b64=base64.b64encode(q.tobytes()).decode('ascii')))
                data['fatigue_frames'].append(dict(month=month,values_b64=base64.b64encode(f.tobytes()).decode('ascii')))
            finish=sim._finish_month
            def observed(*a,s=sim,finish=finish,capture=capture):
                month=s.t;finish(*a)
                if month%12==0:capture(month)
            sim._finish_month=observed
            row['_capture']=capture
        return run
    runtime.StructuralRun=construct
    start=time.perf_counter()
    def progress(month,run):
        print(f'month={month} elapsed={time.perf_counter()-start:.1f}s',flush=True)
        write(OUT/'progress.json',dict(month=month,elapsed_seconds=time.perf_counter()-start))
    try:result=exp.one('R','S',0,params=exp.config['params'],omit_wc=True,fit_only=True,frames=0,progress=progress)
    finally:runtime.StructuralRun=original
    assert len(captured)==1,'Recording namespace already cached: use a new namespace instead of silently returning no frames.'
    result['budget_pass']=not bool(result['overruns']);result['diagnostic_reaction_overrun']=True
    ignored={'elapsed_seconds','cache_file','code_snapshot'}
    assert set(result)==set(reference),(set(result)^set(reference))
    different=[k for k in result if k not in ignored and result[k]!=reference[k]]
    assert not different,different
    write(OUT/'result.json',result)
    run=captured[0];validation={}
    for good,data in records.items():
        capture=data.pop('_capture');sim=run.sims[good]
        if data['frames'][-1]['month']!=run.end-1:capture(run.end-1)
        data['origin']=dict(node=sim.origin_node,month=sim.origin_month) if sim.origin_node is not None else None
        months=[f['month'] for f in data['frames']];assert months==list(range(0,6000,12))+[5999]
        assert len(data['x_frames'])==len(data['fatigue_frames'])==501
        for frame in data['x_frames']:
            q=np.frombuffer(base64.b64decode(frame['values_b64']),dtype='<u2');assert len(q)==sim.n and all(q[v]==0 for v in data['masked_nodes'])
        compressed(SITE/(good+'.json.gz'),data)
        validation[good]=dict(nodes=sim.n,frames=501,months=[months[0],months[-1]],hidden=len(data['masked_nodes']),custom_nodes=len(data['custom_nodes']),origin=data['origin'],gzip_bytes=(SITE/(good+'.json.gz')).stat().st_size)
    # Reuse the identical real EU5 geometry, and assert exact node identity.
    old=ROOT/'docs/design/obsession/experiments/single_wave_playback/fast_p024'
    shared=json.loads(gzip.decompress((old/'map.json.gz').read_bytes()))
    assert shared['names']==exp.graph.names and len(shared['names'])==20893
    (SITE/'map.json.gz').write_bytes((old/'map.json.gz').read_bytes())
    for good in GOODS:
        data=json.loads(gzip.decompress((old/(good+'.json.gz')).read_bytes()))
        assert len(data['frames'])==501 and len(data['frames'][0]['stages'])==20893
        (SITE/('baseline_'+good+'.json.gz')).write_bytes((old/(good+'.json.gz')).read_bytes())
    validation=dict(format='obsession.parameter-replay-validation/1',identical_result_fields=sorted(set(result)-ignored),ignored_metadata=sorted(ignored),summary_match=True,world_hash=result['world_hash'],graph_hash=result['graph_hash'],runtime_hash=exp.runtime_hash,recorder_sha256=hashlib.sha256(recorder).hexdigest(),goods=validation,files={p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in SITE.glob('*.gz')})
    write(OUT/'validation.json',validation);write(SITE/'validation.json',validation)
    print('complete',validation['goods'],flush=True)

if __name__=='__main__':record()
