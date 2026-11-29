"""Regional land-clock calibration review, retaining original formal definitions."""
from pathlib import Path
import argparse, gzip, hashlib, json, sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .graph import load_json
from .metrics import resolve_nodes
from .worlds import Timeline
ROOT=Path(__file__).resolve().parents[2]
DOCS=ROOT/'docs/design/obsession/experiments/land_clock_calibration_20261117'
BASE=ROOT/'tmp/j1517_play_20261116'
CORE=['coffee_1','coffee_2','coffee_3','coffee_5']
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def date(t):return '未达/未观察到' if t is None else f'{1337+t//12}-{t%12+1:02d}'

def annual_reference(folder,targets):
    graph=load_json(folder/'inputs/graph/eu5_1337.json');inp=folder/'inputs/registered_world';pr=read(inp/'world_priors.json');base=read(folder/'inputs/R_base.json');tl=Timeline(graph,[base.get('snapshot',base)],kind='R',facts=read(inp/'world_facts.json')['facts'],seed=0,faith_groups=read(inp/'faith_groups.json'),omit_wc=True,residency_power=pr['foreign_share_quantiles'][pr['r_common_share_quantile']]);assert tl.hash==read(folder/'run_started.json')['world_hash']
    payload=json.loads(gzip.decompress((folder/'annual_coffee.json.gz').read_bytes()));result={r['id']:r for r in read(folder/'result.json')['milestones']};events=read(folder/'inputs.json');mixed=json.loads(gzip.decompress((folder/'selected99/inputs.json.gz').read_bytes())) if (folder/'selected99/inputs.json.gz').exists() else []
    output={}
    for target in targets:
        id=target['id'];nodes=np.array(resolve_nodes(graph,target));output[id]=dict(target=target,nodes=nodes,months=[],shares=[],first_annual=None)
    for frame in payload['frames']:
        state,_=tl.at(frame['month']);codes=(np.frombuffer(frame['stages'].encode('ascii'),dtype=np.uint8)-97)%7
        for row in output.values():
            nodes=row['nodes'];target=row['target'];hot=codes[nodes]>=1 if target['threshold']=='positive' else codes[nodes]>=3;w=state.population[nodes];share=float(w[hot].sum()/w.sum());row['months'].append(frame['month']);row['shares'].append(share)
            if row['first_annual'] is None and share>=.5:row['first_annual']=frame['month']
    for id,row in output.items():
        formal=result.get(id);row['first50']=formal['simulated_month'] if formal is not None else row['first_annual'];row['timing_precision']='exact monthly original formal observer' if formal is not None else 'first observed annual sample only; not a true monthly first date';row['peak_sampled_share']=max(row['shares']);cut=row['first50'] if row['first50'] is not None else 5999;nodes=set(row['nodes'].tolist());pos=[e for e in events if e['good']=='coffee' and e['node'] in nodes and e['month']<=cut and e['accepted'] and e['actual_delta']>0];row['direct_positive_before_first50_or_window']={k:sum(e['kind']==k for e in pos) for k in ['contact','ownership']};row['first_direct_positive']=min((e['month'] for e in pos),default=None);row['recorded_positive_market_country_month_witnesses']=sum(e.get('good')=='coffee' and e.get('node') in nodes and e.get('month',99999)<=cut and e.get('type')=='market' for e in mixed);row['nodes']=row['nodes'].tolist()
    return dict(run=str(folder.relative_to(ROOT)),annual_sha256=sha(folder/'annual_coffee.json.gz'),result_sha256=sha(folder/'result.json'),origin=payload['origin'],source_location_first20=1326 if folder==BASE else None,source_region_first50=result['coffee_0']['simulated_month'],rows=output,precision_note='Annual transitions are sampled; an earlier short transient between annual frames is not excluded. Exact first50 claimed only for original formal monthly rows.')

def estimates(reference):
    rows=[]
    for id,row in reference['rows'].items():
        target=row['target'];hit=row['first50'];tm=round((target['target_year']-1337)*12);tol=target['tolerance_months'];anchors=dict(fixed_origin=1319,source_location_x20=1326,source_region_half=1440)
        match={key:(hit-a)/(tm-a) if hit is not None else None for key,a in anchors.items()};window=[(hit-1319)/(tm+tol-1319),(hit-1319)/(tm-tol-1319)] if hit is not None else None
        rows.append(dict(id=id,target=target['target_year'],baseline_date=date(hit),baseline_timing_precision=row['timing_precision'],matching_speed_by_anchor=match,approximate_window_speed_range=window,predicted_s080_year=1337+(1319+(hit-1319)/.8)/12 if hit is not None else None))
    value=dict(scope='Source-relative duration estimates, not scaled absolute calendar years or a proof of all-parameter impossibility',anchors=dict(origin_month=1319,origin_date='1446-12',source_location_x20=1326,source_location_date='1447-07',source_region_half=1440,source_region_date='1457-01'),rows=rows,initial_candidate=.8,percent='20% slower than original s1;25% longer internal duration;8x current.1 speed',warning='Source-region half date itself changes with rate; its anchor column is sensitivity, not a fixed calendar intercept. Market/ownership feedback means date scaling is approximate.')
    write(DOCS/'source_relative_estimates.json',value);return value

def review(run,label):
    done=read(run/'completed.json');m=read(run/'run_started.json');cal=read(run/'land_calibration.json');assert done['service_complete'] and done['months']==cal['months'];assert m['runtime_hash']=='f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75' and not m['config']['disabled_rules'];rate=m['config']['fixed']['endogenous_time_scale'];profile=cal['profile']
    cache=DOCS/'baseline_annual_reference.json'
    if cache.exists():reference=read(cache);assert reference['annual_sha256']==sha(BASE/'annual_coffee.json.gz')
    else:reference=annual_reference(BASE,profile['targets']);write(cache,reference)
    estimate=estimates(reference);old=reference['rows'];rows=[]
    for item in cal['regions']:
        target=item['id'];before=old[target];row=dict(item,baseline_first50=before['first50'],baseline_date=date(before['first50']),baseline_timing_precision=before['timing_precision'],actual_date=date(item['first50_month']),baseline_direct_positive=before['direct_positive_before_first50_or_window'],baseline_market_witnesses=before['recorded_positive_market_country_month_witnesses']);rows.append(row)
    core=[r for r in rows if r['id'] in CORE];errors=[r['error_months'] for r in core if r['error_months'] is not None];summary=dict(core_in_window=sum(r['within_window'] for r in core),core_early_before_window=sum(r['early_before_window'] for r in core),core_unreached=sum(r['first50_month'] is None for r in core),core_early_of_center=sum(r['error_months'] is not None and r['error_months']<0 for r in core),core_mean_signed_error_months=float(np.mean(errors)) if errors else None,core_mean_abs_error_over_tolerance=float(np.mean([abs(r['error_months'])/r['tolerance_months'] for r in core if r['error_months'] is not None])) if errors else None)
    value=dict(run=str(run.relative_to(ROOT)),months=cal['months'],end_year=1337+cal['months']/12,rate=rate,relative_original_speed_reduction_percent=100*(1-rate),relative_current_slow10_speed_multiplier=rate/.1,anchors=cal['anchors'],core_summary=summary,regions=rows,estimates=estimate,result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),runtime_hash=m['runtime_hash'],limitations=['Normal production mixed channels, not an adjacency-only counterfactual.','Egypt/France/Italy-contact old timings are annual samples; new monthly calibration keeps original splits.','Balkan/Austria/NG/Italy/France displayed even when they conflict with Near East core.','Zero direct contact inside a region does not exclude ownership/shared market or remote paths outside it.'])
    folder=DOCS/label;folder.mkdir(exist_ok=True);write(folder/'comparison.json',value)
    md=[f'# 正常通道陆路区域校准：s={rate:g}',f'实际{cal["months"]}月至{1337+cal["months"]/12:g}；原s1减速{100*(1-rate):g}%，相对当前s.1加快{rate/.1:g}倍。','',f'核心4合窗{summary["core_in_window"]}/4；提前出下界{summary["core_early_before_window"]}；未达{summary["core_unreached"]}；中心前{summary["core_early_of_center"]}/4。','', '|区域/原算子|历史目标±年|原s1|本候选月度|误差年|原direct contact/ownership|候选direct contact/ownership|','|---|---|---|---|---:|---:|---:|']
    for r in rows:
        a=r['baseline_direct_positive'];b=r['direct_positive_before_first50'];error='未达' if r['error_months'] is None else f'{r["error_months"]/12:.2f}';precision='（年度样本）' if 'annual' in r['baseline_timing_precision'] else '';md.append(f'|{r["id"]} {r["name"]} / {r["threshold"]}|{r["target_year"]}±{r["tolerance_months"]/12:g}|{r["baseline_date"]}{precision}|{r["actual_date"]}|{error}|{a["contact"]}/{a["ownership"]}|{b["contact"]}/{b["ownership"]}|')
    md.extend(['','Balkan原本已晚；Austria对ownership敏感，North Germany和Italy接触有明显direct contact。以上是用户指定大陆区域的正常模型校准/外推，不冒称纯邻接唯一因果。原holdout split未改；不拿英/葡/低地/印度拟合。','原source-relative估计与3种起算见source_relative_estimates.json。当前.1是过慢端，原s1是多数近东中心偏早端；不能把.1→.8说成继续降速80%。'])
    (folder/'report.md').write_text('\n'.join(md)+'\n',encoding='utf-8');print(json.dumps(dict(label=label,rate=rate,core=summary,rows=[dict(id=r['id'],date=r['actual_date'],error_years=r['error_months']/12 if r['error_months'] is not None else None) for r in rows]),ensure_ascii=False),flush=True);return value

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',required=True);ap.add_argument('--label',required=True);args=ap.parse_args();review(ROOT/args.run,args.label)
if __name__=='__main__':main()
