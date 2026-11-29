"""Test-only archive integrity and independence from retired scientific storage."""
from copy import deepcopy
from pathlib import Path
import hashlib,json
import pytest
from . import retained_history as history


def test_fixture_reference_closure_and_exact_source_hashes():
    manifest=history._manifest();expected={'manifest.json'}
    for name,identity in manifest['runs'].items():
        assert identity['format']=='obsession.historical-test-identity/1'
        assert set(identity['original_sha256'])=={'run_started.json','source_bundle.json','result.json'}
        assert all(len(value)==64 for value in identity['original_sha256'].values())
        config=identity['config'];expected.add(config['path'])
        assert history.historical_config(name)==json.loads((history.STORE/config['path']).read_bytes())
        for module,row in identity['operators'].items():
            expected.add(row['path']);source=history.historical_operator_source(name,module)
            assert hashlib.sha256(source.encode('utf-8')).hexdigest()==row['original_module_sha256']==row['sha256']
    for name,row in manifest['unit_configs'].items():
        expected.add(row['path']);assert history.unit_config(name)==json.loads((history.STORE/row['path']).read_bytes())
    actual={p.relative_to(history.STORE).as_posix() for p in history.STORE.rglob('*') if p.is_file()}
    assert actual==expected
    assert not any(Path(p).name in ('run_started.json','result.json','source_bundle.json') for p in actual)


def test_historical_values_are_independent_and_never_run_directories():
    name=next(iter(history._manifest()['runs']));before=history.historical_config(name)
    changed=history.historical_config(name);changed['params']['p']=999
    assert history.historical_config(name)==before
    identity=history.historical_identity(name);identity['manifest']['runtime_hash']='changed'
    assert history.historical_identity(name)['manifest']['runtime_hash']!='changed'
    for call in (lambda:history.retained_run(name),lambda:history.historical_identity_path(name),lambda:history.require_full_science(history.STORE)):
        with pytest.raises(ValueError,match='retired|receipt'):call()


def test_all_controls_work_with_old_paths_unavailable(monkeypatch):
    # A real read barrier, not a fallback preference assertion: touching any
    # retired fixture/full-run path would fail this test immediately.
    original=Path.read_bytes
    def allowed(path,*args,**kwargs):
        normalized=path.resolve().as_posix()
        assert 'retained_science_20261115' not in normalized
        assert 'retained_science_20261116' not in normalized
        if '/tmp/' in normalized:assert '/tmp/land080_full_20261117/' in normalized
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,'read_bytes',allowed)
    history._manifest.cache_clear()
    for name,identity in history._manifest()['runs'].items():
        history.historical_config(name);history.historical_identity(name)
        for module in identity['operators']:history.historical_operator_source(name,module)
    for name in history._manifest()['unit_configs']:history.unit_config(name)
    for row in history._manifest()['input_aliases']:
        _,name,relative=row['original'].split('/',2)
        path=history.history_input(name,relative)
        assert path.is_relative_to(history.ROOT/'tmp/land080_full_20261117')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']


def test_operator_byte_tampering_rejected(tmp_path,monkeypatch):
    manifest=history._manifest();name,identity=next((n,r) for n,r in manifest['runs'].items() if r['operators'])
    module,row=next(iter(identity['operators'].items()));target=tmp_path/row['path'];target.parent.mkdir(parents=True)
    target.write_bytes((history.STORE/row['path']).read_bytes()+b'\n')
    monkeypatch.setattr(history,'STORE',tmp_path)
    with pytest.raises(ValueError,match='blob changed'):history.historical_operator_source(name,module)


def test_full_science_accepts_only_retained_current_and_best():
    for name in ('merchant_market_full_20261117','land080_full_20261117'):
        assert history.require_full_science(history.ROOT/'tmp'/name)==history.ROOT/'tmp'/name
    with pytest.raises(ValueError,match='retired'):
        history.require_full_science(history.ROOT/'tmp/j1517_play_20261116')
