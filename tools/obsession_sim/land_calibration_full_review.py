"""Finalize the selected land-clock full run; never promotes selectors itself."""
from pathlib import Path
from copy import deepcopy
import argparse, gzip, hashlib, json, re, shutil, sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .land_calibration_review import review,read,write,sha,date,ROOT,DOCS,BASE
from . import remote_neighbor_review as benchmark
REPLAY=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
SCREEN=ROOT/'tmp/land080_screen_20261117'
SOURCE=ROOT/'tmp/slow10_20261117'

def prefix_check(full):
    count=0;files=0
    for relative in [*list(p.relative_to(SCREEN) for p in SCREEN.glob('*.npz')),*list(p.relative_to(SCREEN) for p in (SCREEN/'selected99').glob('*.npz'))]:
        a=np.load(SCREEN/relative);b=np.load(full/relative);assert set(a.files)==set(b.files)
        for k in a.files:assert np.array_equal(a[k],b[k][:len(a[k])],equal_nan=True),(str(relative),k);count+=1
        files+=1
    annual_fields=0
    for good in ['coffee','tea','tobacco']:
        a=json.loads(gzip.decompress((SCREEN/f'annual_{good}.json.gz').read_bytes()));b=json.loads(gzip.decompress((full/f'annual_{good}.json.gz').read_bytes()))
        for field in ['frames','x_frames','fatigue_frames','owner_frames']:
            old={r['month']:r for r in a[field]};new={r['month']:r for r in b[field]};common=sorted(set(old)&set(new));assert common==list(range(0,4789,12))
            assert all(old[m]==new[m] for m in common);annual_fields+=1
    a=read(SCREEN/'land_calibration_monthly.json');b=read(full/'land_calibration_monthly.json')
    for id,row in a.items():
        for field in ['months','shares','attained_population','total_population','hot_bits']:assert row[field]==b[id][field][:4800],(id,field)
        for field in ['target','nodes','threshold','measurement','bitorder']:assert row[field]==b[id][field],(id,field)
        assert row['population_versions']==[r for r in b[id]['population_versions'] if r['from_month']<4800]
        assert row['first50']==(b[id]['first50'] if b[id]['first50'] is not None and b[id]['first50']<4800 else None)
    for name in ['inputs.json','relay_monthly.json','yemen_monthly.json']:
        x=read(SCREEN/name);y=read(full/name)
        if name=='inputs.json':assert x==[r for r in y if r['month']<4800]
        elif name=='relay_monthly.json':
            for key,row in x.items():
                assert row['nodes']==y[key]['nodes']
                for field in ['months','x','fatigue']:assert row[field]==y[key][field][:4800]
        else:
            for field in ['months','hot_counts','packed_hot_base64']:assert x[field]==y[field][:4800]
    for name in ['actual_inject_events.json.gz','inputs.json.gz']:
        a=json.loads(gzip.decompress((SCREEN/'selected99'/name).read_bytes()));b=json.loads(gzip.decompress((full/'selected99'/name).read_bytes()));assert a==[r for r in b if r['month']<4800],name
    assert read(SCREEN/'selected99/global_monthly.json')==read(full/'selected99/global_monthly.json')[:4800]
    return dict(screen_months=4800,monthly_npz_files=files,monthly_npz_fields=count,NaN_positions_exact=True,calibration_regions=10,calibration_monthly_all_fields_exact=True,actual_inputs_selected_injects_relay_yemen_global_prefix_exact=True,annual_common_months=400,annual_goods_fields=annual_fields,annual_extra_screen_4799='Not in standard full annual frames; not compared/interpolated')

def plot_regions(value,out):
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    labels={'coffee_1':'Hedjaz','coffee_2':'Egypt','coffee_3':'Levant','coffee_4':'Balkans','coffee_5':'Persia','coffee_6':'Italy contact >0','coffee_7':'Italy fashion20','coffee_10':'France20','coffee_11':'Austria','coffee_12':'North Germany'}
    rows=value['regions'];fig,ax=plt.subplots(figsize=(12,8),layout='constrained')
    for i,row in enumerate(rows):
        t=row['target_year'];tol=row['tolerance_months']/12;ax.plot([t-tol,t+tol],[i,i],lw=12,alpha=.25,color='#55996d');ax.plot(t,i,'|',ms=16,color='#226044')
        if row['baseline_first50'] is not None:ax.plot(1337+row['baseline_first50']/12,i-.13,'s' if 'annual' in row['baseline_timing_precision'] else 'o',color='#888',ms=6)
        if row['first50_month'] is not None:ax.plot(1337+row['first50_month']/12,i+.13,'o',color='#286c9d',ms=7)
        else:ax.text(1825,i+.15,'not reached',fontsize=8,ha='right')
    ax.plot([],[],'o',color='#888',label='Original s=1 (square: annual sample)');ax.plot([],[],'o',color='#286c9d',label='Actual full s=.80, monthly');ax.plot([],[],color='#55996d',lw=8,alpha=.35,label='Original target window');ax.set(yticks=range(len(rows)),yticklabels=[labels[r['id']] for r in rows],xlabel='Calendar year of simultaneous current-population half threshold',xlim=(1470,1840),title='Declared land-region calibration and mainland audit\nNormal mixed channels; original population/threshold/splits retained');ax.invert_yaxis();ax.legend(loc='lower right');fig.savefig(out/'land_region_dates.png',dpi=180);fig.savefig(out/'land_region_dates.svg');plt.close(fig)

def finalize(full):
    m=read(full/'run_started.json');source=read(SOURCE/'run_started.json');cfg=deepcopy(m['config']);assert cfg['fixed']['endogenous_time_scale']==.8;cfg['fixed']['endogenous_time_scale']=.1;assert cfg==source['config']
    assert read(full/'completed.json')['months']==6000 and read(full/'completed.json')['service_complete'] and m['runtime_hash']==source['runtime_hash']
    assert read(full/'source_bundle.json')['files']==read(SOURCE/'source_bundle.json')['files']==read(SCREEN/'source_bundle.json')['files']
    for k in ['world_hash','graph_hash','saved_world_inputs','profile_sha256']:assert m[k]==source[k]
    for name,digest in m['saved_world_inputs'].items():assert sha(full/'inputs/registered_world'/name)==digest
    for name in ['inputs/graph/eu5_1337.json','inputs/R_base.json']:assert sha(full/name)==sha(SOURCE/name)
    decision=read(DOCS/'selection_decision.json');assert sha(SCREEN/'result.json')==decision['source_screen_result_sha256'] and sha(SCREEN/'land_calibration.json')==decision['source_screen_calibration_sha256']
    prefix=prefix_check(full);value=review(full,'selected_s080_full_review');dest=DOCS/'selected_s080_full_review';staging=full/'land_replay';staging.mkdir(exist_ok=True)
    for name in ['report.md','comparison.json']:shutil.copyfile(dest/name,staging/name)
    plot_regions(value,dest);shutil.copyfile(dest/'land_region_dates.png',staging/'land_region_dates.png')
    original=benchmark.read
    def saved(p):
        if p.parent==ROOT/'tools/obsession_sim' and p.name in ['regional_targets.json','acceptance_spec.json']:return read(full/'inputs/registered_world'/p.name)
        return original(p)
    benchmark.read=saved
    try:inventory=benchmark.write_benchmarks(full,BASE,dest,staging)
    finally:benchmark.read=original
    for folder in [dest,staging]:
        for name in ['benchmarks.md','benchmarks.html']:
            p=folder/name;p.write_text(p.read_text(encoding='utf-8').replace('当前发布结果','陆路时钟s=.80完整结果').replace('前版','原s1全机制'),encoding='utf-8')
    oldpage=REPLAY/'adjacency_J01517';version=sha(full/'result.json')[:16]+'-land-s080-full'
    for good in ['coffee','tea','tobacco']:
        a=json.loads(gzip.decompress((full/f'annual_{good}.json.gz').read_bytes()));b=json.loads(gzip.decompress((BASE/f'annual_{good}.json.gz').read_bytes()));assert a['nodes']==20893 and a['masked_nodes']==[] and a['origin']==b['origin']
        assert len(a['frames'])==501 and a['frames'][0]['month']==0 and a['frames'][-1]['month']==5999 and a['owner_frames']==b['owner_frames']
        shutil.copyfile(full/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    shutil.copyfile(oldpage/'map.json.gz',staging/'map.json.gz');marker=read(oldpage/'marker_hover.json');oldversion=marker['cache_version'];tm=read(full/'tradition_metadata.json');assert marker['market_names']==tm['market_names'];marker.update(first_marker=tm['first_marker'],run=str(full.relative_to(ROOT)),result_sha256=sha(full/'result.json'),source_bundle_sha256=sha(full/'source_bundle.json'),cache_version=version,semantics='Actual normal-channel s.80 full-run marker latch; original world market membership unchanged');write(staging/'marker_hover.json',marker)
    html=(oldpage/'index.html').read_text(encoding='utf-8').replace(oldversion,version)
    header=f'<header><h1>陆路校准基础 · 内生时钟s=.80</h1><p>相对原s1速度降低20%，内生过程约延长25%；相对十倍慢对照s=.1速度为8倍。J=.1517，商人/ownership正常，未新增商人事实。</p><p><a href="calibration.html">10区域校准与大陆残差</a> · <a href="benchmarks.html?v={version}">原35＋8＋7完整表</a> · <a href="../adjacency_J01517/">原s1对照</a> · <a href="../slow10_J01517/">十倍慢端点对照</a></p><p>汉志/埃及/波斯/奥地利/北德落原窗；Levant晚9.17年出上界，Balkan更晚与Italy接触偏早保留。不把mixed正常通道冒成纯邻接因果。完整6000月三商品各501帧。</p><p id="parameters"></p><p id="status">载入…</p><p id="precision"></p></header>'
    html=re.sub(r'<header>.*?</header>',header,html,flags=re.S);html=html.replace('旧速度全机制J1517对照','陆路校准s=.80完整模拟').replace('邻接J=.1517；其余参数沿用原版','s=.80；原s1减速20%；J=.1517；所有正常通道保留');(staging/'index.html').write_text(html,encoding='utf-8')
    import html as htmlmod
    table='<table><tr><th>区域/算子</th><th>原目标±年</th><th>原s1</th><th>实测s.80</th><th>误差年</th></tr>'+''.join('<tr>'+''.join('<td>'+htmlmod.escape(str(x))+'</td>' for x in [r['name']+' / '+str(r['threshold']),str(r['target_year'])+'±'+str(r['tolerance_months']/12),r['baseline_date']+(' (年度)' if 'annual' in r['baseline_timing_precision'] else ''),r['actual_date'],'未达' if r['error_months'] is None else round(r['error_months']/12,2)])+'</tr>' for r in value['regions'])+'</table>'
    (staging/'calibration.html').write_text('<!doctype html><meta charset="utf-8"><title>陆路校准与大陆残差</title><style>body{font:15px system-ui;max-width:1200px;margin:24px auto}td,th{border:1px solid #ccc;padding:8px}table{border-collapse:collapse;width:100%}img{width:100%}p{line-height:1.7}</style><h1>s=.80：原速度降低20%的实际校准</h1><p><a href="./">完整动画</a> · <a href="benchmarks.html">原35＋8＋7</a> · <a href="comparison.json">原始比较JSON</a></p><p>以固定source1446-12之后的传播时长估计，原核心四区中心匹配约s.76–.86，实际试s.8。核心3/4原窗、0提前出下界；Austria/NG也进原窗。Levant晚9.17年出上界、Balkan更晚，不宣称每行都拟合。原s.1是过慢对照，s.8相对它加速8倍。</p>'+table+'<img src="land_region_dates.png"><p>原holdout未改正式split；Egypt/France/Italy接触按本次授权独立校准/观察。原s1 holdout只有年度样本，不能冒精确月首达。正常模型含ownership与market、区外远程路径；0直接contact不证明纯陆路。原Vienna曾在Bruges接受商人+28后2月接受其ownership+28，新速度下实际路线改变，日期差不能全归为纯邻接净效应。</p>',encoding='utf-8')
    validation=dict(status='complete_full6000_ready_for_audited_promotion',run=str(full.relative_to(ROOT)),rate=.8,original_speed_reduction_percent=20,internal_duration_factor=1.25,slow10_speed_multiplier=8,runtime_hash=m['runtime_hash'],result_sha256=sha(full/'result.json'),source_bundle_sha256=sha(full/'source_bundle.json'),all_channels_enabled=True,kernel_source_exact_to_slow10=True,one_config_field_changed=True,own8_graph_Rbase_exact=True,months=6000,service_complete=True,goods=3,nodes=20893,annual_frames_each=501,unmasked=True,screen_prefix=prefix,core_summary=value['core_summary'],cache_version=version,selection_decision_sha256=sha(DOCS/'selection_decision.json'),observer_warm_neutrality=read(DOCS/'observer_neutrality.json'),benchmark_totals=inventory['totals'])
    write(dest/'validation.json',validation);write(staging/'validation.json',validation)
    public=REPLAY/'land_s080';public.mkdir(exist_ok=True)
    for p in staging.iterdir():
        if p.is_file():shutil.copyfile(p,public/p.name)
    write(DOCS/'full_validation.json',validation);print(json.dumps(dict(ready=True,run=str(full.relative_to(ROOT)),prefix=prefix,url='http://127.0.0.1:8778/land_s080/?autoplay=1',core=value['core_summary']),ensure_ascii=False));return value

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',required=True);args=ap.parse_args();finalize(ROOT/args.run)
if __name__=='__main__':main()
