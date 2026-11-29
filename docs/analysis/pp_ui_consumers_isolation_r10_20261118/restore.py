"""Restore only the round-10 PP UI-consumer isolation; return code to R9 and retain corrected feedback, refusing to overwrite later edits."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import zipfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--apply',action='store_true',help='Restore verified before bytes.')
parser.add_argument('--check',action='store_true',help='Check hashes only (the default).')
args=parser.parse_args()
manifest=json.loads((HERE/'restore_manifest.json').read_text(encoding='utf-8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
conflicts=[];pending=[]
with zipfile.ZipFile(HERE/'restore_before.zip') as archive:
    for name,state in manifest.items():
        path=(ROOT/name).resolve()
        if ROOT not in path.parents:
            raise SystemExit('Unsafe restore path: '+name)
        before=archive.read(name)
        if sha(before)!=state['before']:
            raise SystemExit('Invalid before archive: '+name)
        current=sha(path.read_bytes()) if path.is_file() else None
        if current==state['before']:
            continue
        if current!=state['after']:
            conflicts.append(name)
        else:
            pending.append((path,before))
    if conflicts:
        raise SystemExit('Refusing to overwrite later changes: '+', '.join(conflicts))
    if args.apply:
        for path,before in pending:
            path.write_bytes(before)
        print('Restored '+str(len(pending))+' diagnostic files; unrelated work preserved. Rebuild relevant targets before retesting.')
    else:
        print('Restore check passed: '+str(len(pending))+' files match diagnostic after hashes; no files changed.')
