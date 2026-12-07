"""Run the byte-verified archived reference kernel, never the current kernel.

Only retained best reference2 is supported; ownership-off is retired. The archive contains
source and small metadata; explicit junctions expose retained inputs read-only
by convention. Outputs must be fresh directories in the actual repository.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / 'tmp/merchant_market_archived_reference'
RUNTIME = 'f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75'
RUNS = {'ref2': 'tmp/land080_full_20261117'}
BUNDLES = {'ref2': '37bf05820e29254ffa02082a555bede30224f9c0e00e4619666d35bc2ce84404'}
RESULTS = {'ref2': '76ebf1b752ecf9a8f8339f2b274278a4f3e43e0e7b574d3ea89a4fc1f048f9ad'}
METADATA = ('acceptance_spec.json', 'regional_targets.json', 'world_facts.json',
            'structural_config.json', 'world_priors.json', 'frozen_manifest.json')

def require_retained(reference):
    if reference != 'ref2':
        raise ValueError('ownership-off reproduction is retired: its complete raw archive is no longer retained. Use --reference ref2 for the retained best model; this is not an ownership-off substitute.')
HELPERS = ('single_wave_fit.py', 'round2.py', 'round3_workflow.py')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def verified_source(row):
    source = row['source']
    candidates = [source, source.replace('\r\n', '\n'), source.replace('\r\n', '\n').replace('\n', '\r\n')]
    for text in candidates:
        for encoding in ('utf-8', 'utf-8-sig'):
            raw = text.encode(encoding)
            if sha(raw) == row['sha256']:
                return raw
    raise ValueError('Cannot reconstruct archived bytes: ' + row['sha256'])

def junction(path, target):
    if path.exists():
        if path.resolve() != target.resolve():
            raise ValueError('Wrong existing dependency: ' + str(path))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['cmd', '/c', 'mklink', '/J', str(path), str(target)], check=True, capture_output=True)

def prepare(reference):
    require_retained(reference)
    package = ARCHIVE / reference
    bundle_path = ROOT / RUNS[reference] / 'source_bundle.json'
    assert sha(bundle_path.read_bytes()) == BUNDLES[reference]
    assert sha((bundle_path.parent / 'result.json').read_bytes()) == RESULTS[reference]
    bundle = read(bundle_path)
    assert bundle['runtime_hash'] == RUNTIME
    rows = dict(bundle['files'])
    for name, row in bundle['observer_source'].items():
        name = name if '/' in name else 'tools/obsession_sim/' + name
        if name in rows:
            assert rows[name]['sha256'] == row['sha256']
        rows[name] = row
    manifest = {'reference': reference, 'bundle_sha256': BUNDLES[reference], 'runtime_hash': RUNTIME, 'archived_sources': {}, 'current_unbound_helpers': {}, 'metadata': {}, 'dependencies': {}}
    for name, row in rows.items():
        path = package / name
        raw = verified_source(row)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.read_bytes() != raw:
            raise ValueError('Archive differs: ' + name)
        path.write_bytes(raw)
        manifest['archived_sources'][name] = sha(raw)
    for name in HELPERS:
        src = ROOT / 'tools/obsession_sim' / name
        if not src.exists():
            continue
        dst = package / 'tools/obsession_sim' / name
        raw = src.read_bytes()
        if dst.exists() and dst.read_bytes() != raw:
            raise ValueError('Helper changed since archive creation: ' + name)
        dst.write_bytes(raw)
        manifest['current_unbound_helpers']['tools/obsession_sim/' + name] = sha(raw)
    # Explicit local package prevents the live repository package from winning.
    (package / 'tools/__init__.py').write_bytes(b'')
    # The original constructor checks global frozen metadata before binding the
    # run's self-held own8. Neither old off protocols nor registry snapshots are read.
    metadata = [ROOT / 'tools/obsession_sim' / name for name in METADATA]
    for src in metadata:
        name = str(src.relative_to(ROOT)).replace('\\', '/')
        dst = package / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        raw = src.read_bytes()
        if dst.exists() and dst.read_bytes() != raw:
            raise ValueError('Metadata changed since archive creation: ' + name)
        dst.write_bytes(raw)
        manifest['metadata'][name] = sha(raw)
    for name in ('.eu5-base', *RUNS.values()):
        junction(package / name, ROOT / name)
        manifest['dependencies'][name] = {'target': str((ROOT / name).resolve()), 'access': 'read-only by runner convention; not an OS permission restriction'}
    write(package / 'archive_manifest.json', manifest)
    return package

def verify(reference, out):
    require_retained(reference)
    import numpy as np
    source = ROOT / RUNS[reference]
    original = read(source / 'run_started.json')
    actual = read(out / 'run_started.json')
    checks = {'original_result_sha256': RESULTS[reference], 'original_bundle_sha256': BUNDLES[reference], 'physical_source_files': 18, 'unique_archived_source_files': 25, 'runner_sha256': sha(Path(__file__).read_bytes())}
    for key in ('runtime_hash', 'world_hash', 'graph_hash', 'profile_sha256'):
        assert original[key] == actual[key], key
        checks[key] = actual[key]
    assert actual['config'] == original['config']
    expected_rules = []
    result = read(out / 'result.json')
    assert result['identity']['disabled_rules'] == expected_rules
    assert result['identity']['code'] == RUNTIME
    checks['actual_disabled_rules'] = result['identity']['disabled_rules']
    checks['input_bytes'] = {}
    for path in sorted((out / 'inputs').rglob('*.json')):
        relative = path.relative_to(out)
        if relative.parts[1] == 'code':
            continue
        assert path.read_bytes() == (source / relative).read_bytes(), str(relative)
        checks['input_bytes'][relative.as_posix()] = sha(path.read_bytes())
    assert actual['saved_world_inputs'] == original['saved_world_inputs']
    checks['own8_manifest'] = actual['saved_world_inputs']
    comparisons = {}
    for path in sorted(out.rglob('*monthly.npz')):
        with np.load(path) as fresh, np.load(source / path.relative_to(out)) as saved:
            assert set(fresh.files) == set(saved.files), path.name
            fields = {}
            for key in fresh.files:
                a, b = fresh[key], saved[key]
                # Monthly observers use month as leading axis; constant node tables retain shape.
                prefix = b[:a.shape[0]] if a.ndim and b.ndim and a.shape[1:] == b.shape[1:] else b
                assert np.array_equal(a, prefix, equal_nan=True), (path.name, key, a.shape, b.shape)
                fields[key] = list(a.shape)
            comparisons[path.relative_to(out).as_posix()] = fields
    checks['monthly_npz_prefixes'] = comparisons
    for good in ('coffee', 'tea', 'tobacco'):
        import gzip
        fresh = json.loads(gzip.decompress((out / ('annual_' + good + '.json.gz')).read_bytes()))
        saved = json.loads(gzip.decompress((source / ('annual_' + good + '.json.gz')).read_bytes()))
        for field in ('frames', 'x_frames', 'fatigue_frames', 'owner_frames'):
            assert fresh[field][0] == saved[field][0], (good, field)
    checks['three_goods_initial_frames_equal'] = True
    checks['initial_frame_fields'] = ['frames', 'x_frames', 'fatigue_frames', 'owner_frames']
    checks['scope'] = 'Two-month prefix check only; not a 6000-month reproduction'
    write(out / 'archived_verification.json', checks)
    write(ARCHIVE / (reference + '_verification_receipt.json'), checks)
    return checks

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', choices=('ref2', 'ownership-off'), required=True)
    parser.add_argument('--months', type=int, default=2)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    require_retained(args.reference)
    if not 1 <= args.months <= 6000:
        raise ValueError('months must be in 1..6000')
    out = (ROOT / args.out).resolve()
    if not out.is_relative_to(ROOT / 'tmp') or out.exists():
        raise ValueError('Output must be a fresh directory under actual repository tmp/')
    package = prepare(args.reference)
    command = ['--reproduce-run', RUNS['ref2'], '--months', str(args.months), '--out', str(out)]
    # Fresh interpreter; no imported live tools package and no runtime monkeypatch.
    code = 'import sys,runpy;sys.path.insert(0,sys.argv.pop(1));sys.argv=["epsilon_experiment"]+sys.argv[1:];runpy.run_module("tools.obsession_sim.epsilon_experiment",run_name="__main__")'
    subprocess.run([sys.executable, '-B', '-c', code, str(package), *command], cwd=ROOT, check=True, env={**os.environ, 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'})
    if args.months == 2:
        verify(args.reference, out)
    print('Archived run complete:', out)

if __name__ == '__main__':
    main()
