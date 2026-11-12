"""Three registered p levels using production calendar finite-pulse experiments."""
from pathlib import Path
from copy import deepcopy
import hashlib,json,sys,time
if hasattr(sys.stdout,"reconfigure"):sys.stdout.reconfigure(encoding="utf-8",errors="replace")
from .fatigue_screen import case
ROOT=Path(__file__).resolve().parents[2]
def main():
    baseline=json.loads((ROOT/'tmp/obsession_fatigue_retain_full_20261112/run_started.json').read_text())['config'];out=ROOT/'docs/design/obsession/experiments/adjacency_p';out.mkdir(exist_ok=True);rows=[];start=time.perf_counter()
    for p in (.004,.003,.002):
        cfg=deepcopy(baseline);cfg['params']['p']=p
        for kind,faith,topology,competition in [('pulse','sunni','chain',False),('pulse','sunni','bottleneck',False),('pulse','catholic','chain','wine'),('pulse','catholic','bottleneck','wine'),('source240','sunni','chain',False)]:
            row=case(cfg,'retain',kind,faith,topology,competition);row['p']=p;rows.append(row);print(p,kind,faith,topology,competition,'first1200',row['first_reached'],'first2400',row['first_total_reached_before_second'],'arrivals',row['first_arrivals_before_second'],'second',row['second_reached'],flush=True)
            (out/'screen.json').write_text(json.dumps(dict(format='obsession.adjacency-p-screen/1',scope='Three p values only; finite28 pulse or production240 source; isolated fixture disables nonlocal and market channels intentionally.',elapsed_seconds=time.perf_counter()-start,source_sha256={name:hashlib.sha256((ROOT/'tools/obsession_sim'/name).read_bytes()).hexdigest() for name in ('adjacency_screen.py','fatigue_screen.py','local_excitable.py')},results=rows),indent=2)+'\n')
if __name__=='__main__':main()
