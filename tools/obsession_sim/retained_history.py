"""Explicit test-only historical controls; retired runs are never reconstructed.

Configs are canonical extractions. Operators are exact, SHA-verified original
module bytes. Identity receipts attest original hashes, not retained full blobs.
Input aliases resolve only to SHA-verified identical world inputs in retained best.
"""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[2]
STORE=Path(__file__).parent/'fixtures/historical_test_controls_20261116'
MANIFEST_SHA256='3b6ac41a4fb5a9ab36fbc5e7c9108da675e8ed9686ce863c2ba8a8ecbad15d07'

def _sha(raw):return hashlib.sha256(raw).hexdigest()

@lru_cache(None)
def _manifest():
    raw=(STORE/'manifest.json').read_bytes()
    if _sha(raw)!=MANIFEST_SHA256:raise ValueError('Test-control manifest changed')
    manifest=json.loads(raw)
    if manifest.get('format')!='obsession.historical-test-controls/1':raise ValueError('Wrong test-control format')
    return manifest

def _run(name):
    if not isinstance(name,str) or Path(name).name!=name:raise ValueError('Expected historical basename')
    try:return _manifest()['runs'][name]
    except KeyError:raise FileNotFoundError('No test-only historical control: '+name) from None

def _blob(row):
    path=(STORE/row['path']).resolve()
    if not path.is_relative_to(STORE.resolve()):raise ValueError('Test-control path escapes store')
    raw=path.read_bytes()
    if _sha(raw)!=row['sha256']:raise ValueError('Test-control blob changed: '+str(path))
    return raw

def historical_config(name):
    """Independent value-equal config; never an original run manifest."""
    return json.loads(_blob(_run(name)['config']))

def unit_config(name):
    """Independent original-valued unit fixture; no scientific execution identity."""
    try:row=_manifest()['unit_configs'][name]
    except KeyError:raise FileNotFoundError('No named unit config: '+name) from None
    return json.loads(_blob(row))

def historical_operator_source(name,module):
    """Exact original UTF-8 module source, not a reconstructed source bundle."""
    if Path(module).name!=module:raise ValueError('Expected operator module basename')
    try:row=_run(name)['operators'][module]
    except KeyError:raise FileNotFoundError('No required historical operator: '+name+'/'+module) from None
    if row['sha256']!=row['original_module_sha256']:raise ValueError('Operator identity mismatch')
    return _blob(row).decode('utf-8')

def historical_identity(name):
    """Original identity-hash receipt only; original result/bundle bytes retired."""
    return deepcopy(_run(name))

def history_input(name,relative):
    _run(name) if name in _manifest()['runs'] else None
    original='tmp/'+name+'/'+relative
    row=next((r for r in _manifest()['input_aliases'] if r['original']==original),None)
    if row is None:raise FileNotFoundError('No latest identical-byte input alias: '+original)
    path=(ROOT/row['latest']).resolve();latest=(ROOT/'tmp/land080_full_20261117').resolve()
    if not path.is_relative_to(latest) or _sha(path.read_bytes())!=row['sha256']:
        raise ValueError('Latest own-input alias changed: '+str(path))
    return path

def retained_run(name):
    raise ValueError('Historical run payloads retired; use explicit historical_config/operator_source/identity test-only APIs, not replay paths')

def historical_identity_path(name):
    raise ValueError('Historical identity is a hash receipt, not a run directory; use historical_identity')

def require_full_science(path):
    retained={ROOT/'tmp/merchant_market_full_20261117',ROOT/'tmp/land080_full_20261117'}
    resolved=Path(path).resolve()
    if resolved not in {p.resolve() for p in retained}:
        raise ValueError('Historical full playback retired; only current merchant and best reference2 scientific runs remain')
    if not all((resolved/f'annual_{good}.json.gz').is_file() for good in ('coffee','tea','tobacco')):
        raise ValueError('Retained full scientific arrays missing')
    return resolved
