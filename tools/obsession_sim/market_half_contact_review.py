"""Validate and publish the registered dynamic-market experiment against the count checkpoint."""
from pathlib import Path
from copy import deepcopy
import argparse
import base64
import gzip
import hashlib
import json
import shutil
import sys
import re
import html
import numpy as np
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from .experiment import code_bundle
from .market_count_probe import candidate
from .remote_neighbor_review import write_benchmarks
from .hot_duration_review import coverage, relay_spans
from .p003_review import fit, source_summary, region_summary
from .graph import load_json
ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT/'docs/design/obsession/experiments/market_half_contact'
REPLAY = ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
GOODS = ('coffee', 'tea', 'tobacco')

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def diagnostic_summary(run):
    data=read(run/'market_count_diagnostics.json');summary={}
    for good,rows in data['goods'].items():
        assert len(rows)==6000 and [r['month'] for r in rows]==list(range(6000))
        summary[good]=dict(services=sum(r['services'] for r in rows),positive_services=sum(r['positive_services'] for r in rows),negative_services=sum(r.get('negative_services',0) for r in rows),cold_positive_services=sum(r['cold_positive_services'] for r in rows),positive_offered_total=sum(r.get('positive_offered_total',max(0.,r['offered_total'])) for r in rows),negative_offered_total=sum(r.get('negative_offered_total',0.) for r in rows),max_positive=max(r['max_offered'] for r in rows),min_negative=min(r.get('min_offered',0.) for r in rows),negative_offer_net_writes=sum(r.get('negative_offer_net_writes',0) for r in rows),negative_offer_cooling_writes=sum(r.get('negative_offer_cooling_writes',0) for r in rows),negative_offer_heating_writes=sum(r.get('negative_offer_heating_writes',0) for r in rows),net_delta_during_negative_offer=sum(r.get('net_delta_during_negative_offer',0.) for r in rows))
    return dict(semantics='Offered sign is separate from actual net storage change in the same service after local reaction; not whole-month change or isolated causal contribution',goods=summary)

def market_summary(run):
    meta=read(run/'market_state_metadata.json');path=run/'market_state_monthly.npz';assert sha(path)==meta['npz_sha256']
    data=np.load(path);assert np.array_equal(data['months'],np.arange(6000));summary={}
    for good in GOODS:
        a={field:data[good+'_'+field] for field in ('N','x','f','D','actual_D','I','delta_x')}
        for v in a.values():assert v.shape==(6000,len(meta['market_names'])) and np.all(np.isfinite(v))
        assert np.all((a['x']>=0)&(a['x']<=100)) and np.all((a['f']>=0)&(a['f']<=1)) and np.all(np.diff(a['f'],axis=0)>=0)
        np.testing.assert_array_equal(a['D'],.0025*a['N']);np.testing.assert_array_equal(a['delta_x'],np.diff(a['x'],axis=0,prepend=np.zeros((1,a['x'].shape[1]))));z=a['x']/100.;e0=96*z*z*(1-z);L=29524.5*z**4*(1-z)**8;t=np.clip((z-.2)/.1,0.,1.);w=t*t*(3.-2.*t);q=np.minimum(1.,np.maximum(-a['delta_x']/.5,0.)/.01);expected=.20*np.maximum(a['delta_x'],0.)-.5*((1.-w)*np.minimum(e0,L)+w*L)*q;np.testing.assert_array_equal(a['I'],expected);assert np.all(a['I']>=-64/9-1e-12);assert np.all((-a['I'])[(z<=.2)&(a['I']<0)] <= (e0*q)[(z<=.2)&(a['I']<0)]+1e-12)
        assert np.all(a['actual_D']>=0)
        month,market=map(int,np.unravel_index(np.argmax(a['x']),a['x'].shape));I=a['I']
        summary[good]=dict(peak_x=float(a['x'][month,market]),peak_month=month,peak_market_id=meta['market_names'][market],max_N=int(a['N'].max()),peak_f=float(a['f'].max()),final_max_x=float(a['x'][-1].max()),markets_ever20=int(np.any(a['x']>=20,axis=0).sum()),positive_peak=float(I.max()),negative_peak=float(I.min()),positive_integral=float(np.maximum(I,0).sum()),negative_integral=float(np.minimum(I,0).sum()),platform_nonzero_I=int(np.count_nonzero((a['delta_x']==0)&(I!=0))))
    return dict(phase=meta['phase'],markets=len(meta['market_names']),npz_sha256=sha(path),compressed_bytes=path.stat().st_size,goods=summary)

def add_checkpoint_relation(inventory,docs,staging):
    checkpoint=read(ROOT/'docs/design/obsession/experiments/market_hot_count/benchmarks.json')
    assert checkpoint['producer']['result_sha256']=='4738d6f2f4b5fdf8c01eae22c08d1766a5cbb5ec790b9c53b976be87b53b4b57'
    allrows=inventory['formal']+inventory['other_targets'];best={r['id']:r for r in checkpoint['formal']+checkpoint['other_targets']}
    blocks=[];machine=dict(checkpoint_producer=checkpoint['producer'],checkpoint_totals=checkpoint['totals'],targets=[],negative=[],conditional=[])
    for r in allrows:
        old=best[r['id']];row=[r['id'],str(r.get('actual_date','—'))+' / '+r['status_zh'],str(r.get('previous_date','—'))+' / '+r.get('previous_status_zh','未评分'),str(old.get('actual_date','—'))+' / '+old['status_zh']];machine['targets'].append(dict(id=r['id'],candidate=row[1],previous=row[2],checkpoint=row[3]));blocks.append(row)
    tables=[('35目标与用户最佳count的关系',['ID','本轮half','直接D005前版','用户最佳count'],blocks)]
    oldneg={r['id']:r for r in checkpoint['negative_constraints']};rows=[]
    for r in inventory['negative_constraints']:
        c=oldneg[r['id']];row=[r['id'],r['status_zh']+' / '+str(r['first_date'] or '—'),str(r['previous_first_date'] or '—'),c['status_zh']+' / '+str(c['first_date'] or '—')];rows.append(row);machine['negative'].append(dict(id=r['id'],candidate=row[1],previous_first=row[2],checkpoint=row[3]))
    tables.append(('8负约束与用户最佳count的关系',['ID','本轮half','D005首次','用户最佳count'],rows))
    oldk={r['id']:r for r in checkpoint['conditional_benchmarks']};rows=[]
    counts=lambda c:'/'.join(str(c[k]) for k in ('pass','fail','untriggered'))
    for r in inventory['conditional_benchmarks']:
        c=oldk[r['id']];row=[r['id'],r['status_zh']+' '+counts(r['case_counts']),r['previous_status']+' '+counts(r['previous_case_counts']),c['status_zh']+' '+counts(c['case_counts'])];rows.append(row);machine['conditional'].append(dict(id=r['id'],candidate=row[1],previous=row[2],checkpoint=row[3]))
    tables.append(('7K条件与用户最佳count的关系',['ID','本轮通过/失败/未判','D005前版','用户最佳count'],rows))
    inventory['checkpoint_relation']=machine
    for directory in (docs,staging):
        md='';web=''
        for title,headers,rows in tables:
            md+='\n\n## '+title+'\n\n|'+'|'.join(headers)+'|\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('|'+'|'.join(r)+'|' for r in rows)+'\n'
            web+='<h2>'+html.escape(title)+'</h2><table><tr>'+''.join('<th>'+html.escape(h)+'</th>' for h in headers)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(v)+'</td>' for v in r)+'</tr>' for r in rows)+'</table>'
        path=directory/'benchmarks.md';path.write_text(path.read_text(encoding='utf-8')+md,encoding='utf-8')
        path=directory/'benchmarks.html';path.write_text(path.read_text(encoding='utf-8').replace('</html>',web+'</html>'),encoding='utf-8');write(directory/'benchmarks.json',inventory)
    return inventory

def drive_summary(run):
    from .market_bridge_analysis import arrays
    a=arrays(run/'market_state_monthly.npz');meta=read(run/'market_state_metadata.json');base=read(run/'inputs/R_base.json')['snapshot'];out={}
    for mid in ['10','11']:
        j=meta['market_names'].index(mid);x=a['coffee_x'][:,j];N=a['coffee_N'][:,j];f=a['coffee_f'][:,j];D=a['coffee_D'][:,j];rx=np.diff(x,prepend=0)-a['coffee_actual_D'][:,j]
        first=lambda mask:int(np.flatnonzero(mask)[0]) if np.any(mask) else None
        out[mid]=dict(center=base['markets'][mid]['center'],total_frozen_roster=sum(loc['market']==mid for loc in base['locations'].values()),owned_capacity=sum(loc.get('owner') is not None and loc['market']==mid for loc in base['locations'].values()),first6=first(x>=6),first20=first(x>=20),peak_x=float(x.max()),peak_x_month=int(np.argmax(x)),max_N=int(N.max()),max_N_month=int(np.argmax(N)),windows={})
        out[mid]['hot_count_milestones']={str(threshold):first(N>=threshold) for threshold in (10,20,30,50,80)}
        out[mid]['capacity_scope']='Owned capacity is the frozen R input baseline, not an unverified monthly eligibility denominator; use absolute N as primary.'
        for y0,y1 in [(1546,1573),(1573,1600),(1600,1630)]:
            lo=(y0-1337)*12;hi=(y1-1337)*12;out[mid]['windows'][f'{y0}-{y1}']=dict(N_min=int(N[lo:hi].min()),N_max=int(N[lo:hi].max()),offered_D_mean=float(D[lo:hi].mean()),actual_D_mean=float(a['coffee_actual_D'][lo:hi,j].mean()),reaction_mean=float(rx[lo:hi].mean()),max_x=float(x[lo:hi].max()),end_f=float(f[hi-1]))
    return out

def drive_plot(run,old,destination):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from .market_bridge_analysis import arrays
    fig,axes=plt.subplots(5,1,figsize=(13,12),sharex=True,layout='constrained')
    for path,label,color in [(old,'Previous D005 s=1','#9c7457'),(run,'Candidate s=.5/mixed contact','#216d93')]:
        a=arrays(path/'market_state_monthly.npz');meta=read(path/'market_state_metadata.json');j=meta['market_names'].index('10');years=1337+a['months']/12;x=a['coffee_x'][:,j]
        axes[0].plot(years,a['coffee_N'][:,j],color=color,label=label)
        axes[1].plot(years,a['coffee_D'][:,j],color=color,label=label+' offered drive')
        axes[2].plot(years,x,color=color,label=label+' market x')
        axes[3].plot(years,a['coffee_f'][:,j],color=color,label=label+' retained f')
        axes[4].plot(years,a['coffee_I'][:,j],color=color,label=label+' I')
    axes[0].set_ylabel('Hot locations N / month start');axes[1].set_ylabel('Drive x-points/month');axes[2].set_ylabel('Market x (0..100)');axes[3].set_ylabel('Market fatigue (0..1)');axes[3].set_ylim(0,1);axes[4].set_ylabel('Frozen base I');axes[2].axhline(6,color='#888',ls=':',lw=.7);axes[2].axhline(20,color='#888',ls='--',lw=.7);axes[4].axhline(0,color='#888',lw=.6)
    for ax in axes:ax.legend(fontsize=8,loc='upper left');ax.grid(alpha=.15);ax.set_xlim(1500,1750)
    axes[-1].set_xlabel('Actual monthly simulation year');fig.suptitle('Tarnovo market10 / half internal time and mixed merchant source',fontsize=13)
    fig.savefig(destination,dpi=160);plt.close(fig)

def write_report(inventory,comparison,validation,protocol):
    t=inventory['totals'];old=comparison['old_fit'];best=inventory['checkpoint_relation']['checkpoint_totals'];v=validation['cache_version']
    lines=['# 半速市场与分商品商人来源：完整试验','','2026-11-15。一档6000月R/S/seed0 fit-only；s=.5三商品，coffee/tobacco商人读xM，tea保留shared并标TODO。直接对照上一D005，保留bestcount；联合变化不作单项因果归因。不自动提交/不替代最佳checkpoint。','',f"[当前动画](http://127.0.0.1:8778/?v={v}&autoplay=1) · [上一D005](http://127.0.0.1:8778/drive005/) · [bestcount](http://127.0.0.1:8778/count_checkpoint/) · [完整50表](experiments/market_half_contact/benchmarks.md)。",'',f"到达{old['reached']}→{t['reached']}，严格tol{old['within_tol']}→{t['within_tol']}，累计2tol{old['within_2tol']}→{t['within_2tol']}；bestcount {best['reached']}/{best['within_tol']}/{best['within_2tol']}。",'', '## 市场/桥/商人', '', '![Tarnovo](experiments/market_half_contact/tarnovo_drive_monthly.png)', '', '![实际桥](experiments/market_half_contact/bridge_monthly.png)', '', '驱动与反应、N阈值时间见drive_comparison.json；实际月序和witness见actual_bridge.json。witness是实际合格邻居，不是唯一因果源。区域coffee4仍须同月人口50%，不能由某城/桥通过代替。', '', '商人成功Bernoulli触发及真实来源集合、xM/旧均值、accepted与实际剂量见contact_signal_summary.json；reverse的coldtarget与热source分开。茶仅reader旧策略保留，不是整条轨迹保持旧版。概率/+28/ownership原样。', '', '## 三城同步/退潮及副作用', '', '![三城](experiments/market_half_contact/market_late_locations.png)', '']
    date=lambda t:'N/A' if t is None else f'{1337+t//12:04d}-{t%12+1:02d}'
    for label,data in validation['drive_comparison'].items():
        r=data['10'];n=r['hot_count_milestones']['10'];lag=None if n is None or r['first20'] is None else r['first20']-n
        lines.append(f"{label} m10：N10={date(n)}、xM20={date(r['first20'])}，响应lag={lag}月，maxN={r['max_N']}@{date(r['max_N_month'])}，xM峰{r['peak_x']:.3f}@{date(r['peak_x_month'])}。")
    for label,r in validation['regional_response'].items():lines.append(f"{label} Balkan同期人口峰{r['peak']:.2%}@{date(r['peak_month'])}；首次50%={date(r['first50'])}。")
    lines+=['', '|商品/通道|D005成功触发/accepted/正实际|本轮成功触发/accepted/正实际|', '|---|---|---|']
    for good,channels in validation['contact_signal_summary']['channels'].items():
        for kind,pair in channels.items():
            a=pair['previous'];b=pair['candidate'];lines.append(f"|{good}/{kind}|{a['successful_trials']}/{a['accepted']}/{a['positive_actual']}|{b['successful_trials']}/{b['accepted']}/{b['positive_actual']}|")
    lines+=['', '未归档所有eligible pairs/失败抽样总次数，不据成功记录缺失声称无资格；accepted与饱和/拒绝/实际增量分开。reverse来源集合不等同唯一因果来源，实际门控读数在记录当时捕获。', '']
    for city,r in validation['synchronization']['regions'].items():
        p=r['monthly_pair'];lines.append(f"{city}同期hot峰{p['late_peak']:.2%}→{p['candidate_peak']:.2%}；原firstnegative锚不改。")
        for label,cool in [('D005',p['late_episode'].get('negative_onset_after_market_peak')),('half',r.get('negative_onset_after_market_peak'))]:
            if cool is None:lines.append(label+'无市场20/有效cohort，N/A。');continue
            lines.append(f"{label}首负hot cohort={cool['hot_cohort']}，120/240快照{cool['cohort_followup']['120']}/{cool['cohort_followup']['240']}；首退{cool['first_exit_lag_months']}，删失{cool['exit_right_censored']}，退出后再热{cool['observed_reheated_after_exit']}，120/240内再热{cool['reheated_within120']}/{cool['reheated_within240']}。")
    lines+=['', '服务net变化起点为private reaction之后，不能当整月或市场独立边际效应。所有未达、删失、negative/K见全50表，不以reach替代tol。', '', '## 身份和展示', '', f"- run：`{protocol['candidate_run']}`",f"- runtime：`{validation['runtime_hash']}`",f"- result：`{validation['result_sha256']}`",f"- source：`{validation['source_bundle_sha256']}`", '', f"elapsed/U实际对照：{comparison['performance']}。源reader仍O(1)，shared聚合仍用于其他机制，没有性能保证。", '', '原始source/观察器raw sidecar/hash均保留；旧档案/最佳7bee不改，未commit。动画HTTP/hash验证另存；open_in_codex若queued则未确认可见播放，不操作桌面。']
    (ROOT/'docs/design/obsession/71_Half_Market_Contact_Results.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def region_peak(run):
    data=read(run/'region_monthly.json')['coffee_4'];a=np.asarray(data['shares']);i=int(np.argmax(a));hits=np.flatnonzero(data['met_half']);return dict(peak=float(a[i]),peak_month=int(data['months'][i]),first50=int(data['months'][hits[0]]) if len(hits) else None,denominator='Same-month attained/total population, original coffee4 region selector')

def contact_summary(run,old):
    data=read(run/'contact_signal_diagnostics.json');out={}
    for good in GOODS:
        rows=[r for r in data['records'] if r['good']==good]
        out[good]=dict(reader=data['readers'][good],successful_trials=len(rows),forward=sum(not r['reverse'] for r in rows),reverse=sum(r['reverse'] for r in rows),accepted=sum(r['accepted'] for r in rows),actual_delta=sum(r['actual_delta'] for r in rows),source_x_below20=sum(any(x<20 for x in r['source_market_x']) for r in rows),source_old_mean_below20=sum(any(x<20 for x in r['source_shared_market']) for r in rows),first_month=min((r['month'] for r in rows),default=None),source_markets=sorted({m for r in rows for m in r['source_markets']}))
        for r in rows:
            assert r['source_markets'] and min(r['source_signal'])>=20 and r['offered_amount']==28
            if r['reverse']:assert r['target_signal']<20
    inputs=read(run/'inputs.json');prior=read(old/'inputs.json');channels={}
    for good in GOODS:
        channels[good]={}
        for kind in ('contact','ownership'):
            def values(rows):
                a=[r for r in rows if r['good']==good and r['kind']==kind]
                return dict(successful_trials=len(a),accepted=sum(r['accepted'] for r in a),positive_actual=sum(r['actual_delta']>0 for r in a),actual_delta=sum(r['actual_delta'] for r in a),first_month=min((r['month'] for r in a),default=None))
            channels[good][kind]=dict(previous=values(prior),candidate=values(inputs))
        assert out[good]['successful_trials']==channels[good]['contact']['candidate']['successful_trials']
    return dict(semantics=data['semantics'],observation_limit='No total eligible-pair/failed-draw series was archived; these are successful Bernoulli trials, accepted and actual delta separated. Reverse sources are an eligibility set, not a unique causal origin.',goods=out,channels=channels,tea_TODO='Keep old traditional merchant source eligibility this trial; future unified market-state semantics undecided.')

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--publish', action='store_true');parser.add_argument('--protocol', default='full_protocol.json');args=parser.parse_args()
    protocol_path=DOCS/args.protocol;protocol=read(protocol_path);old,cfg=candidate(protocol);run=ROOT/protocol['candidate_run']
    m=read(run/'run_started.json');prior=read(old/'run_started.json');result=read(run/'result.json');previous=read(old/'result.json');done=read(run/'completed.json')
    assert m['config']==cfg and m['runtime_hash']==protocol['runtime_hash']==code_bundle()['runtime_hash']
    assert m['candidate_protocol_sha256']==sha(protocol_path) and done['manifest']==m
    assert done['service_complete'] and done['months']==result['end_month']==6000 and result['fit_only']
    assert result['params']==previous['params']
    for key in ('world_hash','graph_hash','profile_sha256','seed','months'):assert m[key]==prior[key]
    bundle=read(run/'source_bundle.json');assert sha(run/'source_bundle.json')==m['source_bundle_sha256']
    assert bundle['observer_source']['epsilon_experiment.py']['sha256']==protocol['observer_sha256']
    assert sha(run/'inputs/graph/eu5_1337.json')==m['graph_hash']
    receipt=read(DOCS/'preflight_validation.json');assert receipt['runtime_hash']==m['runtime_hash'] and receipt['tests']['total']==27
    for name, expected in receipt['files'].items():assert sha(ROOT/name)==expected
    before_fit,before_rows=fit(previous);after_fit,after_rows=fit(result);by={r['id']:r for r in before_rows}
    graph=load_json(run/'inputs/graph/eu5_1337.json')
    def late(folder):
        row=read(folder/'yemen_monthly.json');return sum(v>0 for t,v in zip(row['months'],row['hot_counts']) if t>=3156)
    comparison=dict(scope='Joint half market time and per-good merchant source reader; same nominal drive, shape, thresholds, world and scheduling',old_fit=before_fit,new_fit=after_fit,fit_pairs=[dict(id=r['id'],old_year=by[r['id']]['simulated_year'],new_year=r['simulated_year'],old_error_months=by[r['id']]['error_months'],new_error_months=r['error_months']) for r in after_rows],old_coverage=coverage(old,graph),new_coverage=coverage(run,graph),old_relay_spans=relay_spans(old),new_relay_spans=relay_spans(run),old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_violations=previous['violations'],new_violations=result['violations'],old_late_yemen=late(old),new_late_yemen=late(run),performance=dict(old_seconds=read(old/'completed.json')['elapsed_seconds'],new_seconds=done['elapsed_seconds'],old_U=previous['total_U'],new_U=result['total_U'],interpretation='Different trajectories, queue behavior and charged count scans; no isolated Jomini/CPU efficiency claim'),market_count=diagnostic_summary(run),old_market_offer=diagnostic_summary(old))
    staging=run/'replay';staging.mkdir(exist_ok=True)
    inventory=write_benchmarks(run,old,DOCS,staging);inventory=add_checkpoint_relation(inventory,DOCS,staging)
    validation=dict(mode='full6000 half market / mixed merchant source trial',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],runtime_hash=m['runtime_hash'],source_bundle_sha256=sha(run/'source_bundle.json'),result_sha256=sha(run/'result.json'),months=6000,fit_only=True,service_complete=True,world_graph_profile_seed_exact=True,half_time_and_per_good_contact=True,test_evidence=receipt,goods={},market_count=comparison['market_count'])
    for good in GOODS:
        data=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));olddata=json.loads(gzip.decompress((old/f'annual_{good}.json.gz').read_bytes()))
        assert data['masked_nodes']==[] and data['nodes']==olddata['nodes'] and data['custom_nodes']==olddata['custom_nodes'] and data['custom_values']==olddata['custom_values']
        for key in ('frames','x_frames','fatigue_frames','owner_frames'):assert len(data[key])==501 and [r['month'] for r in data[key]]==[r['month'] for r in olddata[key]]
        custom=np.asarray(data['custom_nodes'],dtype=int)
        for i in range(501):
            owner=np.frombuffer(base64.b64decode(data['owner_frames'][i]['values_b64']),dtype='<i4');oldowner=np.frombuffer(base64.b64decode(olddata['owner_frames'][i]['values_b64']),dtype='<i4');x=np.frombuffer(base64.b64decode(data['x_frames'][i]['values_b64']),dtype='<u2');oldx=np.frombuffer(base64.b64decode(olddata['x_frames'][i]['values_b64']),dtype='<u2');f=np.frombuffer(base64.b64decode(data['fatigue_frames'][i]['values_b64']),dtype=np.uint8);stage=np.frombuffer(data['frames'][i]['stages'].encode(),dtype=np.uint8)
            assert np.array_equal(owner,oldowner) and len(x)==len(f)==len(stage)==len(owner)==data['nodes']
            assert np.all(x[owner<0]==0) and np.all(stage[owner<0]==97) and np.all((stage>=97)&(stage<=103))
            assert np.array_equal(x[custom],oldx[custom])
        validation['goods'][good]=dict(frames=501,mask=0,owners_exact=True,customs_unchanged=True)
        shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    # The prior root must still be the actual direct D005 data before it becomes a comparison view.
    oldpage=REPLAY/'drive005'
    if not oldpage.exists():
        assert read(REPLAY.parent.parent/'current_published_run.json')['result_sha256']==protocol['parent_result_sha256']
        for good in GOODS:assert sha(REPLAY/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(REPLAY/'index.html').read_text(encoding='utf-8')
        map_source=REPLAY/'map.json.gz'
    else:
        for good in GOODS:assert sha(oldpage/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(oldpage/'original_index.html').read_text(encoding='utf-8');map_source=oldpage/'map.json.gz'
    version=validation['result_sha256'][:16]+'-half-market-contact';validation['cache_version']=version
    oldversion=read(old/'candidate_validation.json')['cache_version']
    html=template.replace(oldversion,version)
    html=re.sub(r'<title>.*?</title>','<title>半速市场与分商品商人来源试验</title>',html,count=1)
    header="""<header><h1>半速市场与分商品商人来源</h1><p><a href="drive005/">上一D005直接对照</a> · <a href="count_checkpoint/">用户最佳count checkpoint</a></p><p><a href="benchmarks.html?v=VERSION"><strong>完整35＋8＋7表与三方关系</strong></a></p><p>三商品市场时间s=.5，名义D005、历月D0025；coffee/tobacco商人读xM，tea读旧均值。地点/邻接/ownership/调度不变。</p><p>R/S/seed0、6000月fit-only；本轮实验不自动替代checkpoint。</p><p id="parameters">half market · mixed merchant source · no market wake</p><p class="sub">重点核Tarnovo市场低态停滞、桥与Balkan同期覆盖及副作用。</p><p id="status" role="status">正在载入…</p><p id="precision"></p></header>""".replace('VERSION',version)
    html=re.sub(r'<header>.*?</header>',lambda _:header,html,count=1,flags=re.S)
    (staging/'index.html').write_text(html,encoding='utf-8');shutil.copyfile(map_source,staging/'map.json.gz')
    if protocol.get('retry_of'):
        first_run=ROOT/protocol['retry_of'];first=read(first_run/'result.json')
        excluded={'elapsed_seconds','cache_file','code_snapshot','identity'}
        science={k:v for k,v in result.items() if k not in excluded}
        initial_science={k:v for k,v in first.items() if k not in excluded}
        assert science==initial_science, 'Retry changed scientific result fields beyond observer/path/timing metadata'
        validation['retry_scientific_equality']=dict(first_run=protocol['retry_of'],first_result_sha256=sha(first_run/'result.json'),exact=True,compared_fields=sorted(science),excluded_fields=sorted(excluded),reason='Original full physical result survived but export failed; new execution supplies its own complete frames')
        validation['export_fix_checks']=dict(tests='tools/obsession_sim/test_epsilon_export.py',tests_sha256=sha(ROOT/'tools/obsession_sim/test_epsilon_export.py'),passed=2,coverage='NumPy integer/float/bool/array plus real hot donor and cold receiver through full observer/annual/region/yemen/completed export')
    validation['causal_boundary']='Joint s=.5 and coffee/tobacco merchant xM reader; tea merchant shared retained. Not isolated effects. Location/adj/ownership/probability/dose unchanged.'
    formal=inventory['formal'];previous_rows={r['id']:r for r in fit(previous)[1]}
    paired=[r for r in formal if r['error_months'] is not None and previous_rows[r['id']]['error_months'] is not None]
    old_errors=np.array([previous_rows[r['id']]['error_months'] for r in paired],dtype=float);new_errors=np.array([r['error_months'] for r in paired],dtype=float)
    validation['timing_calibration']=dict(paired_reached=len(paired),current_missing=[r['id'] for r in formal if r['error_months'] is None],old_median_signed_error_months=float(np.median(old_errors)) if len(paired) else None,new_median_signed_error_months=float(np.median(new_errors)) if len(paired) else None,old_median_absolute_error_months=float(np.median(np.abs(old_errors))) if len(paired) else None,new_median_absolute_error_months=float(np.median(np.abs(new_errors))) if len(paired) else None,current_early_beyond_tolerance=sum(r['error_months'] is not None and r['error_months'] < -12*r['tolerance_years'] for r in formal),old_early_beyond_tolerance=sum(previous_rows[r['id']]['error_months'] is not None and previous_rows[r['id']]['error_months'] < -12*r['tolerance_years'] for r in formal),scope='Frozen24 formal targets; paired error summaries exclude unreached only with missing IDs explicitly shown, never a substitute for reach/tolerance')
    validation['signed_markets']=market_summary(run)
    from .market_half_contact_analysis import synchronization,plot_synchrony
    validation['synchronization']=synchronization(run,old)
    write(DOCS/'synchronization.json',validation['synchronization'])
    plot_synchrony(run,old,validation['synchronization'],DOCS/'market_late_locations.png')
    from .market_bridge_analysis import summarize as bridge_summary,plot as bridge_plot
    validation['actual_bridge']=bridge_summary(run,old)
    validation['previous_bridge']=bridge_summary(old,old)
    validation['drive_comparison']=dict(previous=drive_summary(old),candidate=drive_summary(run))
    validation['regional_response']={label:region_peak(folder) for label,folder in [('previous',old),('candidate',run)]}
    write(DOCS/'regional_response.json',validation['regional_response'])
    write(DOCS/'drive_comparison.json',validation['drive_comparison'])
    drive_plot(run,old,DOCS/'tarnovo_drive_monthly.png')
    write(DOCS/'actual_bridge.json',validation['actual_bridge'])
    bridge_plot(run,old,validation['actual_bridge'],DOCS/'bridge_monthly.png')
    write(DOCS/'market_state_summary.json',validation['signed_markets'])
    validation['contact_signal_summary']=contact_summary(run,old)
    write(DOCS/'contact_signal_summary.json',validation['contact_signal_summary'])
    raw_receipt=read(run/'observer_raw_receipt.json')
    for name, row in raw_receipt['files'].items():assert sha(ROOT/row['raw_sidecar'])==row['raw_sha256']==bundle['observer_source'][name]['sha256']
    validation['observer_raw_evidence']=raw_receipt
    validation['review_sources']={str(path.relative_to(ROOT)):sha(path) for path in (Path(__file__),ROOT/'tools/obsession_sim/remote_neighbor_review.py',ROOT/'tools/obsession_sim/market_half_contact_analysis.py',ROOT/'tools/obsession_sim/market_bridge_analysis.py')}
    validation['files']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'}
    write_report(inventory,comparison,validation,protocol)
    write(DOCS/'comparison.json',comparison);write(DOCS/'full_validation.json',validation);write(run/'candidate_validation.json',validation);write(staging/'validation.json',validation)
    if args.publish:
        if not oldpage.exists():
            oldpage.mkdir()
            for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):shutil.copyfile(REPLAY/name,oldpage/name)
            shutil.copyfile(oldpage/'index.html',oldpage/'original_index.html')
            oldhtml=(oldpage/'index.html').read_text(encoding='utf-8')
            oldhtml=re.sub(r'href="(drive005|late_drive003|c96_calibration|signed_phase|dynamic_level|count_checkpoint|hot_h07|any_hot_v2|any_hot_v1|normalized_continuous|p003_original_fatigue|baseline)/',r'href="../\1/',oldhtml)
            oldhtml=oldhtml.replace('</h1>','</h1><p><a href="../">查看当前半速市场与商人来源试验</a></p>',1)
            (oldpage/'index.html').write_text(oldhtml,encoding='utf-8')
            saved=read(oldpage/'validation.json');saved['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);saved['navigation_update_only']=True;write(oldpage/'validation.json',saved)
            shutil.copyfile(REPLAY.parent.parent/'current_published_run.json',run/'parent_published_pointer.json')
        for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):
            temp=REPLAY/(name+'.new');shutil.copyfile(staging/name,temp);temp.replace(REPLAY/name)
        pointer=dict(kind='published half-market/mixed-contact experiment, not adopted user checkpoint',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmarks_markdown=str((DOCS/'benchmarks.md').relative_to(ROOT)),benchmarks_json=str((DOCS/'benchmarks.json').relative_to(ROOT)),benchmark_totals=inventory['totals'],handoff='docs/design/obsession/71_Half_Market_Contact_Results.md',standalone_reproduction_run=protocol['candidate_run'],comparison_raw_retired=False,comparison_animation_url='http://127.0.0.1:8778/drive005/',checkpoint_animation_url='http://127.0.0.1:8778/count_checkpoint/',retired_playbacks=['any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'])
        target=DOCS.parent/'current_published_run.json';temp=target.with_suffix('.json.new');write(temp,pointer);temp.replace(target)
    print(json.dumps(dict(validated=True,published=args.publish,fit=after_fit,cache_version=version,diagnostics=comparison['market_count']),ensure_ascii=False))

if __name__=='__main__': main()
