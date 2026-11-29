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
DOCS = ROOT/'docs/design/obsession/experiments/market_drive005'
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
        np.testing.assert_array_equal(a['D'],.005*a['N']);np.testing.assert_array_equal(a['delta_x'],np.diff(a['x'],axis=0,prepend=np.zeros((1,a['x'].shape[1]))));z=a['x']/100.;e0=96*z*z*(1-z);L=29524.5*z**4*(1-z)**8;t=np.clip((z-.2)/.1,0.,1.);w=t*t*(3.-2.*t);q=np.minimum(1.,np.maximum(-a['delta_x'],0.)/.01);expected=.20*np.maximum(a['delta_x'],0.)-((1.-w)*np.minimum(e0,L)+w*L)*q;np.testing.assert_array_equal(a['I'],expected);assert np.all(a['I']>=-128/9-1e-12);assert np.all((-a['I'])[(z<=.2)&(a['I']<0)] <= (e0*q)[(z<=.2)&(a['I']<0)]+1e-12)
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
        old=best[r['id']];row=[r['id'],str(r.get('actual_date','—'))+' / '+r['status_zh'],str(r.get('previous_date','—'))+' / '+r.get('previous_status_zh','未评分'),str(old.get('actual_date','—'))+' / '+old['status_zh']];machine['targets'].append(dict(id=r['id'],candidate=row[1],dynamic=row[2],checkpoint=row[3]));blocks.append(row)
    tables=[('35目标与用户最佳count的关系',['ID','本轮late','直接late前版','用户最佳count'],blocks)]
    oldneg={r['id']:r for r in checkpoint['negative_constraints']};rows=[]
    for r in inventory['negative_constraints']:
        c=oldneg[r['id']];row=[r['id'],r['status_zh']+' / '+str(r['first_date'] or '—'),str(r['previous_first_date'] or '—'),c['status_zh']+' / '+str(c['first_date'] or '—')];rows.append(row);machine['negative'].append(dict(id=r['id'],candidate=row[1],dynamic_first=row[2],checkpoint=row[3]))
    tables.append(('8负约束与用户最佳count的关系',['ID','本轮late','late首次','用户最佳count'],rows))
    oldk={r['id']:r for r in checkpoint['conditional_benchmarks']};rows=[]
    counts=lambda c:'/'.join(str(c[k]) for k in ('pass','fail','untriggered'))
    for r in inventory['conditional_benchmarks']:
        c=oldk[r['id']];row=[r['id'],r['status_zh']+' '+counts(r['case_counts']),r['previous_status']+' '+counts(r['previous_case_counts']),c['status_zh']+' '+counts(c['case_counts'])];rows.append(row);machine['conditional'].append(dict(id=r['id'],candidate=row[1],dynamic=row[2],checkpoint=row[3]))
    tables.append(('7K条件与用户最佳count的关系',['ID','本轮通过/失败/未判','late前版','用户最佳count'],rows))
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
    fig,axes=plt.subplots(4,1,figsize=(13,11),sharex=True,layout='constrained')
    for path,label,color in [(old,'Previous D=.003','#9c7457'),(run,'Candidate D=.005','#216d93')]:
        a=arrays(path/'market_state_monthly.npz');meta=read(path/'market_state_metadata.json');j=meta['market_names'].index('10');years=1337+a['months']/12;x=a['coffee_x'][:,j]
        axes[0].plot(years,a['coffee_N'][:,j],color=color,label=label)
        axes[1].plot(years,a['coffee_D'][:,j],color=color,label=label+' offered drive')
        axes[2].plot(years,x,color=color,label=label+' market x')
        axes[3].plot(years,a['coffee_I'][:,j],color=color,label=label+' I')
    axes[0].set_ylabel('Hot locations N / month start');axes[1].set_ylabel('Drive x-points/month');axes[2].set_ylabel('Market x (0..100)');axes[3].set_ylabel('Frozen base I');axes[2].axhline(6,color='#888',ls=':',lw=.7);axes[2].axhline(20,color='#888',ls='--',lw=.7);axes[3].axhline(0,color='#888',lw=.6)
    for ax in axes:ax.legend(fontsize=8,loc='upper left');ax.grid(alpha=.15);ax.set_xlim(1500,1750)
    axes[-1].set_xlabel('Actual monthly simulation year');fig.suptitle('Tarnovo market10 / configuration-only drive test / same physical runtime',fontsize=13)
    fig.savefig(destination,dpi=160);plt.close(fig)

def write_report(inventory,comparison,validation,protocol):
    t=inventory['totals'];old=comparison['old_fit'];best=inventory['checkpoint_relation']['checkpoint_totals'];version=validation['cache_version'];drive=validation['drive_comparison']
    lines=['# 市场推动力D=.005N试验','','2026-11-14。只改fixed.market_count_per_location .003→.005，未提高触发阈值/新增映射，late负曲线、up/q、地点/市场算子、正常调度、目标/世界/种子和物理runtime均不变。一档6000月R/S/seed0 fit-only；最佳checkpoint7bee0159/tag保留，不自动提交。','',f"[本轮动画](http://127.0.0.1:8778/?v={version}&autoplay=1) · [上一D003 late](http://127.0.0.1:8778/late_drive003/) · [最佳count](http://127.0.0.1:8778/count_checkpoint/) · [完整50表与三方关系](experiments/market_drive005/benchmarks.md)。",'',f"到达{old['reached']}→{t['reached']}，严格tol{old['within_tol']}→{t['within_tol']}，累计2tol{old['within_2tol']}→{t['within_2tol']}；最佳count {best['reached']}/{best['within_tol']}/{best['within_2tol']}。",'',
    '## m10推动与低态停滞','','![实际Tarnovo市场N/驱动/x/I](experiments/market_drive005/tarnovo_drive_monthly.png)','','N是月初已hot地点绝对数，D是市场x点/月，不除人口或市场大小。reaction是由真实x差和实际接受D分离的市场反应净项，包含其zero-cutoff；不是地点私人反应或潜在驱动。提高D能否更早跨低态阻力取决于实际N反馈，不把先前固定N预测当full。','']
    for label,rows in drive.items():
        for mid,row in rows.items():lines.append(f"{label} market{mid}/{row['center']}：有主容量{row['owned_capacity']}；首6={row['first6']}、首20={row['first20']}、峰x={row['peak_x']:.5f}@{row['peak_x_month']}、峰N={row['max_N']}@{row['max_N_month']}，N首次10/20/30/50/80={row['hot_count_milestones']}；容量为冻结基准，主指标使用绝对N；低态窗口={row['windows']}。")
    lines+=['','## 实际桥与Balkan','','![新实际桥月序与上一late](experiments/market_drive005/bridge_monthly.png)','','双方本轮均有真实bridge_monthly；表/日志另给相同字段精确月度对照，不借年度帧伪造旧月序。图中旧年度点仅为额外原观察参照。','', '|节点|旧late首20/首sender|D005首20/首sender|','|---|---|---|']
    for name,r in validation['actual_bridge']['nodes'].items():
        o=validation['previous_bridge']['nodes'][name];lines.append(f"|{name}|{o['first_end20']}/{o['first_sender_qualified']}|{r['first_end20']}/{r['first_sender_qualified']}|")
    lines+=['','区域coffee4必须同月人口hot≥50%，桥通/单城hot不能代替区域验收；精确月度覆盖见comparison.old/new_coverage，峰市场分解若另算仅用原数据。actual chosen witness说明本次合格邻居，不是唯一因果父节点；source/market/adj及B依原observer记录。','',
    '## 同步退潮及副作用','']
    for city,r in validation['synchronization']['regions'].items():
        pair=r['monthly_pair'];oldcool=pair['late_episode'].get('negative_onset_after_market_peak');newcool=r.get('negative_onset_after_market_peak');lines.append(f"{city}同期hot峰{pair['late_peak']:.2%}→{pair['candidate_peak']:.2%}。")
        for label,cool in [('oldlate',oldcool),('D005',newcool)]:
            if cool is None:lines.append(label+'无可判市场20负相位，N/A，不算成功。');continue
            lines.append(f"{label}首负hot{cool['hot_cohort']}，120快照{cool['cohort_followup']['120']}、240快照{cool['cohort_followup']['240']}，首退出{cool['first_exit_lag_months']}、删失{cool['exit_right_censored']}；退出后再热{cool['observed_reheated_after_exit']}，120/240内{cool['reheated_within120']}/{cool['reheated_within240']}，再热删失{cool['reheat_right_censored']}。")
    lines+=['','负时钟仍原first I<0，幅度阈值仅诊断；服务net before是private reaction之后，不能当整月或独立因果。所有未达/删失保留。完整negative/K及bestcount关系在50表。', '',
    '## 身份和验证','','物理源码逐SHA等父run6e，原111门禁按原收据继承；仅ε路由/注册增加新版本，新2项候选配置与非空正负/桥全出口通过，未冒称旧111所有文件SHA未变。完整run有自己的观察器档案/原字节附证，旧run/协议/hash不改。','',f"- run：`{protocol['candidate_run']}`；直接对照：`{protocol['comparison_run']}`。",f"- runtime：`{validation['runtime_hash']}`。",f"- result SHA：`{validation['result_sha256']}`。",f"- source_bundle SHA：`{validation['source_bundle_sha256']}`。",'', '[完整验证](experiments/market_drive005/full_validation.json)、[m10驱动配对](experiments/market_drive005/drive_comparison.json)、[桥实际新旧月序](experiments/market_drive005/actual_bridge.json)、[机制68](68_Market_Drive005.md)。只是一档配置干预，实际反馈可能影响别处提前/冷却，不能仅看Tarnovo就选新最佳。']
    (ROOT/'docs/design/obsession/69_Market_Drive005_Results.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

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
    receipt=read(DOCS/'preflight_validation.json');assert receipt['runtime_hash']==m['runtime_hash'] and receipt['tests']['passed']==111
    for name, expected in receipt['files'].items():assert sha(ROOT/name)==expected
    assert receipt['tests']['inherited'] and receipt['new_candidate_checks']['passed']==2
    for name,expected in receipt['physical_source_files'].items():assert bundle['files'][name]['sha256']==expected
    before_fit,before_rows=fit(previous);after_fit,after_rows=fit(result);by={r['id']:r for r in before_rows}
    graph=load_json(run/'inputs/graph/eu5_1337.json')
    def late(folder):
        row=read(folder/'yemen_monthly.json');return sum(v>0 for t,v in zip(row['months'],row['hot_counts']) if t>=3156)
    comparison=dict(scope='Only configuration D coefficient .003 to.005; same physical runtime, late shape, thresholds, world and scheduling',old_fit=before_fit,new_fit=after_fit,fit_pairs=[dict(id=r['id'],old_year=by[r['id']]['simulated_year'],new_year=r['simulated_year'],old_error_months=by[r['id']]['error_months'],new_error_months=r['error_months']) for r in after_rows],old_coverage=coverage(old,graph),new_coverage=coverage(run,graph),old_relay_spans=relay_spans(old),new_relay_spans=relay_spans(run),old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_violations=previous['violations'],new_violations=result['violations'],old_late_yemen=late(old),new_late_yemen=late(run),performance=dict(old_seconds=read(old/'completed.json')['elapsed_seconds'],new_seconds=done['elapsed_seconds'],old_U=previous['total_U'],new_U=result['total_U'],interpretation='Different trajectories, queue behavior and charged count scans; no isolated Jomini/CPU efficiency claim'),market_count=diagnostic_summary(run),old_market_offer=diagnostic_summary(old))
    staging=run/'replay';staging.mkdir(exist_ok=True)
    inventory=write_benchmarks(run,old,DOCS,staging);inventory=add_checkpoint_relation(inventory,DOCS,staging)
    validation=dict(mode='full6000 configuration-only D005 drive trial',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],runtime_hash=m['runtime_hash'],source_bundle_sha256=sha(run/'source_bundle.json'),result_sha256=sha(run/'result.json'),months=6000,fit_only=True,service_complete=True,world_graph_profile_seed_exact=True,configuration_only_D003_to_D005=True,test_evidence=receipt,goods={},market_count=comparison['market_count'])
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
    # The prior root must still be the actual H.7 data before it becomes a comparison view.
    oldpage=REPLAY/'late_drive003'
    if not oldpage.exists():
        assert read(REPLAY.parent.parent/'current_published_run.json')['result_sha256']==protocol['parent_result_sha256']
        for good in GOODS:assert sha(REPLAY/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(REPLAY/'index.html').read_text(encoding='utf-8')
        map_source=REPLAY/'map.json.gz'
    else:
        for good in GOODS:assert sha(oldpage/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(oldpage/'original_index.html').read_text(encoding='utf-8');map_source=oldpage/'map.json.gz'
    version=validation['result_sha256'][:16]+'-market-drive005';validation['cache_version']=version
    oldversion=read(old/'candidate_validation.json')['cache_version']
    html=template.replace(oldversion,version)
    html=re.sub(r'<title>.*?</title>','<title>市场推动力试验 · D=.005N / late负曲线不变</title>',html,count=1)
    header="""<header><h1>市场推动力试验 · D=.005N / late负曲线不变</h1><p><a href="late_drive003/">上一D=.003 late直接对照</a> · <a href="count_checkpoint/">用户最佳count checkpoint</a></p><p><a href="benchmarks.html?v=VERSION"><strong>完整35＋8＋7表与三方关系</strong></a></p><p>只提高全局每个已hot地点推动量：D=.003N→.005N。没有提高阈值、无新映射，late负曲线/up/q/算子/调度/物理源码均不变。</p><p>R/S/seed0、6000月fit-only；本轮实验不自动替代checkpoint。</p><p id="parameters">D005 only · runtime6e unchanged · no market wake</p><p class="sub">重点核Tarnovo市场低态停滞、桥与Balkan同期覆盖及副作用。</p><p id="status" role="status">正在载入…</p><p id="precision"></p></header>""".replace('VERSION',version)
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
    validation['causal_boundary']='D reduced .01 to.003 and negative curve changed to bounded stage envelope; up.20 retained. Joint calibration, not isolated down-gain causality. Source/adj and private reaction untouched.'
    formal=inventory['formal'];previous_rows={r['id']:r for r in fit(previous)[1]}
    paired=[r for r in formal if r['error_months'] is not None and previous_rows[r['id']]['error_months'] is not None]
    old_errors=np.array([previous_rows[r['id']]['error_months'] for r in paired],dtype=float);new_errors=np.array([r['error_months'] for r in paired],dtype=float)
    validation['timing_calibration']=dict(paired_reached=len(paired),current_missing=[r['id'] for r in formal if r['error_months'] is None],old_median_signed_error_months=float(np.median(old_errors)) if len(paired) else None,new_median_signed_error_months=float(np.median(new_errors)) if len(paired) else None,old_median_absolute_error_months=float(np.median(np.abs(old_errors))) if len(paired) else None,new_median_absolute_error_months=float(np.median(np.abs(new_errors))) if len(paired) else None,current_early_beyond_tolerance=sum(r['error_months'] is not None and r['error_months'] < -12*r['tolerance_years'] for r in formal),old_early_beyond_tolerance=sum(previous_rows[r['id']]['error_months'] is not None and previous_rows[r['id']]['error_months'] < -12*r['tolerance_years'] for r in formal),scope='Frozen24 formal targets; paired error summaries exclude unreached only with missing IDs explicitly shown, never a substitute for reach/tolerance')
    validation['signed_markets']=market_summary(run)
    from .market_drive_analysis import synchronization,plot_synchrony
    validation['synchronization']=synchronization(run,old)
    write(DOCS/'synchronization.json',validation['synchronization'])
    plot_synchrony(run,old,validation['synchronization'],DOCS/'market_late_locations.png')
    from .market_bridge_analysis import summarize as bridge_summary,plot as bridge_plot
    validation['actual_bridge']=bridge_summary(run,old)
    validation['previous_bridge']=bridge_summary(old,old)
    validation['drive_comparison']=dict(previous=drive_summary(old),candidate=drive_summary(run))
    write(DOCS/'drive_comparison.json',validation['drive_comparison'])
    drive_plot(run,old,DOCS/'tarnovo_drive_monthly.png')
    write(DOCS/'actual_bridge.json',validation['actual_bridge'])
    bridge_plot(run,old,validation['actual_bridge'],DOCS/'bridge_monthly.png')
    write(DOCS/'market_state_summary.json',validation['signed_markets'])
    raw_receipt=read(run/'observer_raw_receipt.json')
    for name, row in raw_receipt['files'].items():assert sha(ROOT/row['raw_sidecar'])==row['raw_sha256']==bundle['observer_source'][name]['sha256']
    validation['observer_raw_evidence']=raw_receipt
    validation['review_sources']={str(path.relative_to(ROOT)):sha(path) for path in (Path(__file__),ROOT/'tools/obsession_sim/remote_neighbor_review.py',ROOT/'tools/obsession_sim/market_drive_analysis.py',ROOT/'tools/obsession_sim/market_bridge_analysis.py')}
    validation['files']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'}
    write_report(inventory,comparison,validation,protocol)
    write(DOCS/'comparison.json',comparison);write(DOCS/'full_validation.json',validation);write(run/'candidate_validation.json',validation);write(staging/'validation.json',validation)
    if args.publish:
        if not oldpage.exists():
            oldpage.mkdir()
            for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):shutil.copyfile(REPLAY/name,oldpage/name)
            shutil.copyfile(oldpage/'index.html',oldpage/'original_index.html')
            oldhtml=(oldpage/'index.html').read_text(encoding='utf-8')
            oldhtml=re.sub(r'href="(c96_calibration|signed_phase|dynamic_level|count_checkpoint|hot_h07|any_hot_v2|any_hot_v1|normalized_continuous|p003_original_fatigue|baseline)/',r'href="../\1/',oldhtml)
            oldhtml=oldhtml.replace('</h1>','</h1><p><a href="../">查看当前市场晚退潮桥接试验</a></p>',1)
            (oldpage/'index.html').write_text(oldhtml,encoding='utf-8')
            saved=read(oldpage/'validation.json');saved['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);saved['navigation_update_only']=True;write(oldpage/'validation.json',saved)
            shutil.copyfile(REPLAY.parent.parent/'current_published_run.json',run/'parent_published_pointer.json')
        for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):
            temp=REPLAY/(name+'.new');shutil.copyfile(staging/name,temp);temp.replace(REPLAY/name)
        pointer=dict(kind='published configuration-only D005 drive experiment, not adopted user checkpoint',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmarks_markdown=str((DOCS/'benchmarks.md').relative_to(ROOT)),benchmarks_json=str((DOCS/'benchmarks.json').relative_to(ROOT)),benchmark_totals=inventory['totals'],handoff='docs/design/obsession/69_Market_Drive005_Results.md',standalone_reproduction_run=protocol['candidate_run'],comparison_raw_retired=False,comparison_animation_url='http://127.0.0.1:8778/late_drive003/',checkpoint_animation_url='http://127.0.0.1:8778/count_checkpoint/',retired_playbacks=['any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'])
        target=DOCS.parent/'current_published_run.json';temp=target.with_suffix('.json.new');write(temp,pointer);temp.replace(target)
    print(json.dumps(dict(validated=True,published=args.publish,fit=after_fit,cache_version=version,diagnostics=comparison['market_count']),ensure_ascii=False))

if __name__=='__main__': main()
