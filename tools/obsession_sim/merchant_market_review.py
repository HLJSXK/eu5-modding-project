"""Validate/publish the independent strong merchant-market experiment."""
from pathlib import Path
from copy import deepcopy
import argparse,gzip,hashlib,json,re,shutil,sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .merchant_market_comparison import ROOT,DOCS,BASES,read,write,sha,compare
from . import remote_neighbor_review as benchmark
from .structural import model_params
REPLAY=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
SOURCE=BASES['ownership_off']
def date(t):return '未达' if t is None or t<0 else f'{1337+t//12}-{t%12+1:02d}'

def finalize(full):
    m=read(full/'run_started.json');base=read(SOURCE/'run_started.json');protocol=read(DOCS/'protocol.json');assert sha(ROOT/m['merchant_protocol'])==m['merchant_protocol_sha256'];assert m['runtime_hash']==protocol['runtime_hash'] and base['runtime_hash']==protocol['source_runtime_hash'];assert read(full/'completed.json')['months']==6000 and read(full/'completed.json')['service_complete']
    cfg=deepcopy(m['config']);assert cfg['fixed'].pop('merchant_market_pulse')==28 and cfg['fixed'].pop('merchant_market_wake') is True and cfg['fixed'].pop('merchant_market_receipt_gain')==1;assert cfg==base['config'] and m['config']['disabled_rules']==['ownership']
    for key in ['world_hash','graph_hash','profile_sha256','saved_world_inputs']:assert m[key]==base[key]
    for name,digest in m['saved_world_inputs'].items():assert sha(full/'inputs/registered_world'/name)==sha(SOURCE/'inputs/registered_world'/name)==digest
    for name in ['inputs/graph/eu5_1337.json','inputs/R_base.json']:assert sha(full/name)==sha(SOURCE/name)
    actual=read(full/'merchant_execution.json');expected=deepcopy(m['config']);expected['params']=model_params(expected);assert actual['actual_config']==expected and actual['actual_disabled_rules']==['ownership'] and actual['ownership_calls']==0 and actual['service_complete'];assert read(full/'result.json')['identity']['disabled_rules']==['ownership'];assert not any(x['kind']=='ownership' for x in read(full/'inputs.json'))
    assert sha(ROOT/protocol['reference_record'])==protocol['reference_record_sha256'];assert read(full/'land_calibration.json')['profile']==read(SOURCE/'land_calibration.json')['profile']
    markets=compare(full);staging=full/'merchant_replay';staging.mkdir(exist_ok=True);source_read=benchmark.read
    def saved(p):
        if p.parent==ROOT/'tools/obsession_sim' and p.name in ['regional_targets.json','acceptance_spec.json']:return read(full/'inputs/registered_world'/p.name)
        return source_read(p)
    benchmark.read=saved
    try:inventory=benchmark.write_benchmarks(full,SOURCE,DOCS,staging)
    finally:benchmark.read=source_read
    for folder in [DOCS,staging]:
        for name in ['benchmarks.md','benchmarks.html']:
            p=folder/name;p.write_text(p.read_text(encoding='utf-8').replace('当前发布结果','商人市场激活强对照').replace('前版','原商人/ownership-off基准'),encoding='utf-8')
    before={x['id']:x for x in read(SOURCE/'land_calibration.json')['regions']};ref={x['id']:x for x in read(BASES['reference2']/'land_calibration.json')['regions']};land=[]
    for row in read(full/'land_calibration.json')['regions']:
        id=row['id'];land.append(dict(id=id,name=row['name'],threshold=row['threshold'],split=row['split'],target_year=row['target_year'],reference2_month=ref[id]['first50_month'],original_merchant_month=before[id]['first50_month'],enhanced_month=row['first50_month'],reference2_date=date(ref[id]['first50_month']),original_merchant_date=date(before[id]['first50_month']),enhanced_date=date(row['first50_month']),error_months=row['error_months']))
    comparison=dict(arms=markets['arms'],market_comparison=markets,land_regions=land,global_benchmarks=dict(reference2=read(REPLAY/'land_s080/benchmarks.json')['totals'],ownership_off=read(REPLAY/'ref2_ownership_off/benchmarks.json')['totals'],enhanced=inventory['totals']),scope='Strong independent merchant-to-market experiment with ownership off, not current replacement or land-speed refit');write(DOCS/'comparison.json',comparison);write(staging/'comparison.json',comparison)
    version=sha(full/'result.json')[:16]+'-merchant-market-gain1';oldpage=REPLAY/'ref2_ownership_off';oldmarker=read(oldpage/'marker_hover.json');oldver=oldmarker['cache_version'];meta=read(full/'tradition_metadata.json');assert oldmarker['market_names']==meta['market_names'];oldmarker.update(first_marker=meta['first_marker'],run=str(full.relative_to(ROOT)),result_sha256=sha(full/'result.json'),source_bundle_sha256=sha(full/'source_bundle.json'),cache_version=version,semantics='Actual enhanced merchant experiment marker latch; market_x crosses20 after accepted real merchant pulse, not forced flag');write(staging/'marker_hover.json',oldmarker)
    for good in ['coffee','tea','tobacco']:
        data=json.loads(gzip.decompress((full/f'annual_{good}.json.gz').read_bytes()));old=json.loads(gzip.decompress((SOURCE/f'annual_{good}.json.gz').read_bytes()));assert data['nodes']==20893 and data['masked_nodes']==[] and len(data['frames'])==501 and data['owner_frames']==old['owner_frames'];assert data['origin']==old['origin']
        for field in ['frames','x_frames','fatigue_frames','owner_frames']:assert data[field][0]==old[field][0]
        shutil.copyfile(full/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    shutil.copyfile(oldpage/'map.json.gz',staging/'map.json.gz');html=(oldpage/'index.html').read_text(encoding='utf-8').replace(oldver,version);header=f'<header><h1>商人市场激活 · 独立强增强实验</h1><p>ownership关闭；s=.80/J=.1517/native_gain=.16保留。真实商人成功返回→目的市场次月最多28脉冲，专属gain1，实际吸收后一次FIFO全市场唤醒；地点与市场疲劳独立门禁。</p><p><a href="market_effects.html">三方市场实际覆盖与持久性</a> · <a href="benchmarks.html?v={version}">原35＋8＋7完整表</a> · <a href="../ref2_ownership_off/">原商人/ownership-off基准</a> · <a href="../reference_2/">参考版本2正式基准</a></p><p>这是明显增强，不是微调或已校准的新current；marker仍由实际Mx≥20产生，完整6000月三商品各501帧。</p><p id="parameters"></p><p id="status">载入…</p><p id="precision"></p></header>';html=re.sub(r'<header>.*?</header>',header,html,flags=re.S);html=html.replace('参考版本2 ownership-off独立对照','商人市场激活强增强独立对照').replace('s=.80/J=.1517；仅领地回流关闭；商人/市场/邻接及其它机制保留','ownership off；merchant pulse28/gain1/事件一次FIFO唤醒；native gain.16/s.8/J.1517');(staging/'index.html').write_text(html,encoding='utf-8')
    import html as esc
    table='<table><tr><th>市场</th><th>分支</th><th>首次Mx20</th><th>首次热人口≥半</th><th>峰热人口比例</th></tr>'+''.join('<tr>'+''.join('<td>'+esc.escape(str(v))+'</td>' for v in [case['name'],arm,date(case[arm]['first_market20']),date(case[arm]['first_population_half20']),round(case[arm]['peak_population_share'],4)])+'</tr>' for case in markets['cases'] for arm in ['reference2','ownership_off','enhanced'])+'</table>'
    landtable='<table><tr><th>原区域/阈值</th><th>参考2正常</th><th>关回流/原商人</th><th>关回流/增强商人</th></tr>'+''.join('<tr>'+''.join('<td>'+esc.escape(str(v))+'</td>' for v in [r['id']+' '+r['name']+' / '+str(r['threshold']),r['reference2_date'],r['original_merchant_date'],r['enhanced_date']])+'</tr>' for r in land)+'</table>'
    (staging/'market_effects.html').write_text('<!doctype html><meta charset="utf-8"><title>商人市场实际效果</title><style>body{font:15px system-ui;max-width:1250px;margin:24px auto}td,th{border:1px solid #ccc;padding:7px}table{border-collapse:collapse;width:100%}img{width:100%}p{line-height:1.7}</style><h1>从地点返回到真实市场激活</h1><p><a href="./">实验动画</a> · <a href="../ref2_ownership_off/">原商人基准</a> · <a href="../reference_2/">参考版本2</a> · <a href="comparison.json">机器数据</a></p><p>原London/Venice最终能热，但首商人后分别等56.7/130.9年才Mx20；Lisbon原185次正商人输入，market峰2.198，未半热。新增机制给实际target market次月脉冲并仅在吸收后一次唤醒，不改全局自然市场倍率/陆地速度。</p>'+table+'<img src="three_arm_market_effect.png"><p>新增强分母为每月真实owned非zone市场成员/人口，包含f1、冷、不可达成员；指标不是private marker或单点峰值。三处旧基准已核monthly cohort完整，其余旧市场只年度观测不冒月度首次。热人口half月份总数与最长连续段另存JSON，避免瞬时尖峰冒持续热度。</p><h2>原10区域口径副作用</h2>'+landtable+'<p>商人事实/概率/地点+28保留，ownership仍关闭；来源marker/host-local residency不改。新脉冲可造成明显更快和更早传播，完整35＋8＋7如实列出，不自动替换参考2。真实接收按batch聚合，K5首个国家/欧洲见证是实际服务后接受的商人分量，不伪造某节点+28；K4保留当月真实country集合。native负冷却与外来正输入按receiver fullf分别处理。</p>',encoding='utf-8');shutil.copyfile(DOCS/'three_arm_market_effect.png',staging/'three_arm_market_effect.png')
    protected=read(DOCS/'protected_before.json')
    for name,row in protected.items():assert sha(ROOT/name)==row['sha256'] and (ROOT/name).stat().st_size==row['bytes'],name
    validation=dict(status='complete_independent_merchant_market_experiment',source_run=str(SOURCE.relative_to(ROOT)),run=str(full.relative_to(ROOT)),months=6000,service_complete=True,actual_disabled_rules=['ownership'],native_controls_s=.8,J=.1517,native_gain=.16,merchant_gain=1,pulse=28,world_inputs_exact=True,reference2_immutable_record_sha256=protocol['reference_record_sha256'],source_runtime_hash=base['runtime_hash'],runtime_hash=m['runtime_hash'],result_sha256=sha(full/'result.json'),source_bundle_sha256=sha(full/'source_bundle.json'),only_registered_three_config_changes=True,actual_market_observer=read(full/'merchant_market_metadata.json'),global_benchmarks=comparison['global_benchmarks'],preflight=read(DOCS/'preflight.json'),protected_original_files=len(protected),protected_all_exact=True,frames=501,nodes=20893,goods=3,unmasked=True,cache_version=version,current_not_replaced=True)
    write(DOCS/'validation.json',validation);write(staging/'validation.json',validation);public=REPLAY/'merchant_market_gain1';public.mkdir(exist_ok=True)
    for p in staging.iterdir():
        if p.is_file():shutil.copyfile(p,public/p.name)
    print(json.dumps(dict(completed=True,public='http://127.0.0.1:8778/merchant_market_gain1/?autoplay=1',global_benchmarks=comparison['global_benchmarks'],market_cases=markets['cases']),ensure_ascii=False));return comparison

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',required=True);a=p.parse_args();finalize(ROOT/a.run)
if __name__=='__main__':main()
