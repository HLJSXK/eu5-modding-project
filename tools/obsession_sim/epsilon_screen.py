"""Three bounded epsilon levels on the current p=.00375 retained-fatigue baseline."""
from pathlib import Path
from copy import deepcopy
import hashlib,json,sys,time
if hasattr(sys.stdout,"reconfigure"):sys.stdout.reconfigure(encoding="utf-8",errors="replace")
from .fatigue_screen import case
ROOT=Path(__file__).resolve().parents[2]
def main():
    raise RuntimeError('Historical epsilon_screen retired after retention cleanup; original config/source in working_baseline_archive/20261115_pre_retention. Do not run it against mutable latest config.')
    baseline=json.loads((ROOT/'docs/design/obsession/experiments/current_working_config.json').read_text());out=ROOT/'docs/design/obsession/experiments/epsilon_slowdown';rows=[];begin=time.perf_counter()
    for eps in (.002,.00175,.0015):
        cfg=deepcopy(baseline);cfg['fixed']['local_excitable_eps']=eps
        for kind,faith,top,competition in [('source240','sunni','chain',False),('pulse','sunni','chain',False),('pulse','catholic','bottleneck','wine'),('neighbor_market','sunni','chain',False),('weak1200','catholic','chain',False)]:
            row=case(cfg,'retain',kind,faith,top,competition);row['epsilon']=eps;rows.append(row);print(eps,kind,'first width',row['first_center_hot_months'],'fpeak',row['first_center_f_peak'],'arrivals',row['first_arrivals_before_second'],'second reached/months',row['second_reached'],row['second_hot_center_months'],flush=True)
    files=[Path(__file__),ROOT/'tools/obsession_sim/fatigue_screen.py',ROOT/'tools/obsession_sim/local_excitable.py'];payload=dict(scope='15 fixed production fixtures; eps only, no added model state. Weak1200 probe is first strong pulse, not a second epidemic.',elapsed_seconds=time.perf_counter()-begin,sources={p.name:dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),source=p.read_text()) for p in files},results=rows);(out/'screen.json').write_text(json.dumps(payload,indent=2)+'\n')
if __name__=='__main__':main()
