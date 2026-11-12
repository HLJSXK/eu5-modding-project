import json
from .test_structural import tiny_world
from .graph import save_json
from .experiment import Experiment

def test_explicit_snapshot_bypasses_observers_and_preserves_same_input_bytes(tmp_path,monkeypatch):
    g,snapshot=tiny_world();graph=tmp_path/'graph.json';save_json(g,graph);out=tmp_path/'out';cached=out/'inputs/R_base.json';cached.parent.mkdir(parents=True);cached.write_text(json.dumps({'snapshot':snapshot,'build_signature':'original'},indent=7),encoding='utf-8');before=cached.read_bytes()
    def forbidden(*a,**k):raise AssertionError('must not rebuild from observer/setup')
    monkeypatch.setattr('tools.obsession_sim.experiment.historical_base',forbidden)
    experiment=Experiment(graph,[],tmp_path/'empty_reference',out,base_snapshot_path=cached)
    assert experiment.base==snapshot and not experiment.observers
    assert cached.read_bytes()==before

def test_new_output_copies_explicit_saved_snapshot(tmp_path):
    g,snapshot=tiny_world();graph=tmp_path/'graph.json';save_json(g,graph);source=tmp_path/'saved.json';source.write_text(json.dumps({'snapshot':snapshot}),encoding='utf-8');out=tmp_path/'out';experiment=Experiment(graph,[],tmp_path/'reference',out,base_snapshot_path=source)
    assert json.loads((out/'inputs/R_base.json').read_text())['snapshot']==snapshot
