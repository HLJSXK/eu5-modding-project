"""Rebuild slow-clock verification figures from the executed native probe arrays."""
from pathlib import Path
import argparse, hashlib, json, sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def build(probe,reference,docs):
    r=read(probe/'results.json');old_r=read(reference/'results.json');assert r['cases'][0]==old_r['cases'][0] and r['prefix']==old_r['prefix']
    arrays_exact={}
    for name in ['coffee_christian_1.npz','full_world_prefix_s1.npz']:
        a=np.load(probe/name);b=np.load(reference/name);arrays_exact[name]=set(a.files)==set(b.files) and all(np.array_equal(a[k],b[k]) for k in a.files);assert arrays_exact[name]
    a=np.load(probe/'tea_default_1.npz')['x'][:,1];b=np.load(probe/'tea_default_0.1.npz')['x'][:,1];firsta=int(np.flatnonzero(a>=20)[0]);firstb=int(np.flatnonzero(b>=20)[0])
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False});fig,ax=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for axis,series,color,label,xmax in [(ax[0,0],a,'#2271a5','Original endogenous clock (s=1)',60),(ax[0,1],b,'#bd5c32','Tenfold slower clock (s=0.1)',600)]:
        axis.plot(np.arange(len(series))/12,series,color=color,lw=2);axis.axhline(20,color='#777',ls='--',lw=1);axis.set(xlim=(0,xmax),ylim=(0,105),xlabel='Elapsed calendar years',ylabel='Actual native intensity x',title=label)
    ax[0,0].axvline(firsta/12,color='#2271a5',ls=':');ax[0,0].text(15,70,f'First x20: {firsta/12:.2f} years\nHot phase: 19.00 years');ax[0,1].axvline(firstb/12,color='#bd5c32',ls=':');ax[0,1].text(150,70,f'First x20: {firstb/12:.2f} years\nHot phase: 190.25 years')
    ax[1,0].plot(np.arange(len(a))/12,a,label='s=1',color='#2271a5');ax[1,0].plot(np.arange(len(b))*.1/12,b,label='s=0.1, time divided by10',color='#bd5c32',ls='--');ax[1,0].set(xlim=(0,60),ylim=(0,105),xlabel='Internal-time years (calendar years x s)',ylabel='Actual native intensity x',title='Shape comparison after time normalization');ax[1,0].legend()
    rows=[]
    for label in [v['case'] for v in r['cases'] if v['rate']==1]:
        original,slow=[v for v in r['cases'] if v['case']==label];rows.append(dict(case=label,first_hop_time_ratio=slow['metrics'][1]['first20']/original['metrics'][1]['first20'],donor_hot_duration_ratio=slow['metrics'][0]['first_hot_months']/original['metrics'][0]['first_hot_months'],peak_old=original['metrics'][0]['peak'],peak_slow=slow['metrics'][0]['peak']))
    y=np.arange(len(rows));ax[1,1].barh(y-.15,[v['first_hop_time_ratio'] for v in rows],height=.3,label='First-hop delay',color='#2271a5');ax[1,1].barh(y+.15,[v['donor_hot_duration_ratio'] for v in rows],height=.3,label='Donor hot duration',color='#bd5c32');ax[1,1].axvline(10,color='#555',ls='--');ax[1,1].set(yticks=y,yticklabels=[v['case'] for v in rows],xlim=(0,11),xlabel='Slow / original elapsed time',title='Different affinities and incumbent competition');ax[1,1].legend(loc='lower left')
    fig.suptitle('Native isolated5-location chain: same initial +28 impulse, same thresholds and J=.1517\nPhysical time-scale test, not a full-world outcome',fontsize=13);fig.savefig(docs/'native_clock_10x.png',dpi=180);fig.savefig(docs/'native_clock_10x.svg');plt.close(fig)
    fig,ax=plt.subplots(2,2,figsize=(12,7),layout='constrained')
    for i,(prefix,field,title) in enumerate([('source','x','Native finite coffee source: same480 offered x-points'),('market','market','Native market: same fixed normalized N=25 forcing')]):
        original=np.load(probe/f'{prefix}_1.npz')[field][:,0];slow=np.load(probe/f'{prefix}_0.1.npz')[field][:,0]
        ax[i,0].plot(np.arange(len(original))/12,original,label='Original',color='#2271a5');ax[i,0].plot(np.arange(len(slow))/12,slow,label='Tenfold slower',color='#bd5c32');ax[i,0].set(xlim=(0,650),ylim=(0,105),xlabel='Calendar years',ylabel='x',title=title);ax[i,0].legend()
        ax[i,1].plot(np.arange(len(original))/12,original,label='Original',color='#2271a5');ax[i,1].plot(np.arange(len(slow))*.1/12,slow,label='Slow time /10',color='#bd5c32',ls='--');ax[i,1].set(xlim=(0,65),ylim=(0,105),xlabel='Internal-time years',ylabel='x',title='Normalized-time shape overlay');ax[i,1].legend()
    fig.suptitle('Continuous source and market clocks stretch together; no weakened total source pulse',fontsize=13);fig.savefig(docs/'source_market_clock_10x.png',dpi=180);plt.close(fig)
    path=docs/'probe_validation.json';v=read(path) if path.exists() else {}
    v.update(kind='Isolated native physical time-scale validation; not full-world result',default_s1_compatibility=dict(archived_source_native5node1600months_exact=True,full_world2month_prefix_exact=True,arrays_exact=arrays_exact),cases=rows,source_pulse=r['source_pulse'],market=r['market'],tea_recipient=dict(first20_old_month=firsta,first20_slow_month=firstb,first20_ratio=firstb/firsta,hot_old_months=228,hot_slow_months=2283),native_results_path=str((probe/'results.json').relative_to(ROOT)),native_results_sha256=sha(probe/'results.json'),reference_results_path=str((reference/'results.json').relative_to(ROOT)),reference_results_sha256=sha(reference/'results.json'),array_files={str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size) for p in probe.glob('*.npz')},producer_files={name:sha(ROOT/'tools/obsession_sim'/name) for name in ['time_scale_probe.py','time_scale_probe_review.py']},commands=dict(native='-m tools.obsession_sim.time_scale_probe --source-run <absolute retained J1517> --out <fresh absolute native out>',figures='-m tools.obsession_sim.time_scale_probe_review --probe tmp/slow10_probe_20261117 --reference tmp/slow10_reference_probe_20261117'),limitations=['Isolated native fixture has domestic merchants/no historical facts; not full world.','Incumbent-wine fifth node below20 by16000 months; do not assert permanent extinction.','Euler splitting resolution and criticality affect exact phase ratios; external calendar28-point inputs unchanged in full world.'])
    path.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Figures rebuilt from17 raw NPZ; default archived-source compatibility exact')

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--probe',default='tmp/slow10_probe_20261117');ap.add_argument('--reference',default='tmp/slow10_reference_probe_20261117');ap.add_argument('--docs',default='docs/design/obsession/experiments/time_scale10_20261117');args=ap.parse_args();build(ROOT/args.probe,ROOT/args.reference,ROOT/args.docs)
if __name__=='__main__':main()
