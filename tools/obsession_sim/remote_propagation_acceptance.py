"""Mandatory long-window remote-neighbor acceptance before publishing a result."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,re,subprocess,sys
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .experiment import code_bundle
ROOT=Path(__file__).resolve().parents[2]
TESTS=('tools/obsession_sim/test_remote_neighbor_contract.py','tools/obsession_sim/test_any_hot_adjacency.py','tools/obsession_sim/test_hot_fatigue_duration.py')

def run_checks(receipt):
    env=os.environ.copy();env['PYTHONUTF8']='1'
    result=subprocess.run([sys.executable,'-m','pytest',*TESTS,'-q','-p','no:cacheprovider'],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8')
    text=result.stdout+result.stderr
    passes=re.findall(r'\b(\d+) passed\b',text)
    if result.returncode or passes!=['30'] or re.search(r'\b(?:skipped|xfailed|xpassed|deselected)\b',text):raise RuntimeError('Acceptance requires all18 remote/default plus12 hot-phase tests:30 actual passes and zero skip/xfail/deselection; publishing blocked.\n'+text)
    record=dict(status='passed',required_count=30,base_remote_count=18,hot_phase_count=12,passed_count=30,skipped=0,xfailed=0,deselected=0,runtime_hash=code_bundle()['runtime_hash'],checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),tests={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in TESTS},windows='Actual complete windows: default80, sustained360, single-arrival900, owner-birth180, candidateH.7 mutual/single-ownership1400; isolated1600',summary=text.strip())
    path=Path(receipt);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');return record

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--receipt',required=True);args=parser.parse_args()
    print(json.dumps(run_checks(ROOT/args.receipt),ensure_ascii=False))
if __name__=='__main__':main()
