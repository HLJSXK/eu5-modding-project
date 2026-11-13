"""Exercise real observer/export with a forced hot donor and queued cold receivers."""
from pathlib import Path
import gzip
import json
import sys
import numpy as np
from . import epsilon_experiment as observer
from . import experiment as runtime
ROOT=Path(__file__).resolve().parents[2]

def test_numpy_observer_json_round_trip(tmp_path):
    path=tmp_path/'numpy.json'
    observer.write(path,dict(integer=np.int64(3),floating=np.float64(.5),boolean=np.bool_(True),array=np.array([1,2],dtype=np.int32)))
    assert json.loads(path.read_text())==dict(integer=3,floating=.5,boolean=True,array=[1,2])

def test_export(tmp_path,monkeypatch):
    out=tmp_path/'r';actual=runtime.StructuralRun;injected=[]
    def seeded(*args,**kwargs):
        run=actual(*args,**kwargs);sim=run.sims['coffee'];sim.open_wave()
        donor=7348
        assert sim.inject(donor,28,'event',{})
        neighbors=[v for v in sim.g.outgoing[donor] if run.state.owner[v]>=0 and not sim.zone_mask[v]]
        assert neighbors and any(sim.x[v]==0 for v in neighbors)
        injected.append(dict(fixture_only=True,donor=donor,amount=28,queued_neighbors=neighbors))
        return run
    monkeypatch.setattr(runtime,'StructuralRun',seeded)
    monkeypatch.setattr(sys,'argv',['epsilon_experiment','--reproduce-run','tmp/obsession_market_count_full_20261114','--months','2','--out',str(out)])
    observer.main()
    assert injected
    stats=json.loads((out/'market_count_diagnostics.json').read_text())
    assert sum(v['cold_positive_services'] for v in stats['goods']['coffee'])>0
    for good in ('coffee','tea','tobacco'):
        payload=json.loads(gzip.decompress((out/f'annual_{good}.json.gz').read_bytes()))
        for field in ('frames','x_frames','fatigue_frames','owner_frames'):assert len(payload[field])==2
    for name in ('region_monthly.json','yemen_monthly.json','inputs.json','relay_monthly.json','diagnostic.json','any_hot_audit.json','result.json','completed.json'):
        json.loads((out/name).read_text())
    done=json.loads((out/'completed.json').read_text())
    assert done['months']==2 and done['service_complete']
    observer.write(out/'fixture_receipt.json',dict(semantics='Explicitly injected fixture; not a candidate scientific run',injected=injected,cold_positive_services=sum(v['cold_positive_services'] for v in stats['goods']['coffee']),complete_export=True))
