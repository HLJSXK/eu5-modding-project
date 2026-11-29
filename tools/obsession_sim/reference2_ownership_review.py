"""Validate and export the independent reference2 ownership-off intervention."""
from pathlib import Path
from copy import deepcopy
import argparse,base64,gzip,hashlib,json,re,shutil,sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from . import remote_neighbor_review as benchmark
from .ownership_off_review import channel_evidence
from .structural import model_params
ROOT=Path(__file__).resolve().parents[2]
DOCS=ROOT/'docs/design/obsession/experiments/ref2_ownership_off_20261117'
BASE=ROOT/'tmp/land080_full_20261117'
REPLAY=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def date(t):return '未达' if t is None else f'{1337+t//12}-{t%12+1:02d}'
def protection():
    files=read(DOCS/'protected_before.json')
    for name,row in files.items():assert sha(ROOT/name)==row['sha256'] and (ROOT/name).stat().st_size==row['bytes'],name
    return dict(files=len(files),all_exact=True,reference2_raw49_bytes=179117572,current_scientific_config_SHA='789d52a1bf782c7013aa49f0586e46c1c425eda4a80eed5286683fc0f5cfe827')
def plot_regions(rows):
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(12,8),layout='constrained')
    for i,row in enumerate(rows):
        t=row['target_year'];tol=row['tolerance_months']/12;ax.plot([t-tol,t+tol],[i,i],lw=11,color='#6c9b75',alpha=.25)
        for key,dy,color in [('reference_month',-.13,'#2577a6'),('off_month',.13,'#bc602c')]:
            if row[key] is not None:ax.plot(1337+row[key]/12,i+dy,'o',color=color,ms=6)
            else:ax.text(1830,i+dy,'not reached',color=color,ha='right',fontsize=8)
    ax.plot([],[],'o',color='#2577a6',label='Reference2: ownership on');ax.plot([],[],'o',color='#bc602c',label='Same s=.80: ownership off');ax.set(yticks=range(len(rows)),yticklabels=[r['id']+' '+r['name']+' / '+str(r['threshold']) for r in rows],xlabel='First simultaneous current-population half threshold (calendar year)',xlim=(1470,1840),title='Reference2 ownership-channel intervention\nOriginal population, thresholds, formal splits and all other channels retained');ax.invert_yaxis();ax.legend(loc='lower right');fig.savefig(DOCS/'region_ownership_effect.png',dpi=180);plt.close(fig)
def point_curves(run):
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    old=read(BASE/'relay_monthly.json');new=read(run/'relay_monthly.json');events=read(BASE/'inputs.json');points=[];fig,axes=plt.subplots(2,1,figsize=(13,7),layout='constrained')
    for ax,(name,node) in zip(axes,[('Lisbon',2708),('London',381)]):
        row=dict(name=name,node=node)
        for label,folder,data,color in [('reference2',BASE,old,'#2577a6'),('ownership_off',run,new,'#bc602c')]:
            values=np.array(data[str(node)]['x'])[:,data[str(node)]['nodes'].index(node)];months=np.array(data[str(node)]['months']);assert months.tolist()==list(range(6000));hits=np.flatnonzero(values>=20);row[label]=dict(first20=int(hits[0]) if len(hits) else None,peak=float(values.max()),semantics='Single location monthly effective x; not regional half-population')
            ax.plot(1337+months/12,values,label=label,color=color,lw=1.2)
        own=[e for e in events if e['good']=='coffee' and e['node']==node and e['kind']=='ownership' and e['actual_delta']>0];ax.plot([1337+e['month']/12 for e in own],[105]*len(own),'|',color='#714a9a',alpha=.5,label=f'Reference ownership receipts ({len(own)})');ax.axhline(20,color='#777',lw=.7,ls='--');ax.set(title=name+' coffee: actual monthly intensity',xlim=(1450,1837),ylim=(0,110),ylabel='Intensity x');ax.legend(fontsize=9);points.append(row)
    axes[-1].set_xlabel('Calendar year');fig.suptitle('Remote return spillover observations, not land-speed calibration');fig.savefig(DOCS/'return_spillover_curves.png',dpi=180);plt.close(fig);return points

def execute(run):
    protected=protection();m=read(run/'run_started.json');parent=read(BASE/'run_started.json');cfg=deepcopy(m['config']);assert cfg['disabled_rules']==['ownership'];cfg['disabled_rules']=[];assert cfg==parent['config']
    assert m['runtime_hash']==parent['runtime_hash']=='f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75' and m['config']['fixed']['endogenous_time_scale']==.8
    for key in ['world_hash','graph_hash','saved_world_inputs','profile_sha256']:assert m[key]==parent[key]
    for name,digest in m['saved_world_inputs'].items():assert sha(run/'inputs/registered_world'/name)==sha(BASE/'inputs/registered_world'/name)==digest
    for name in ['inputs/graph/eu5_1337.json','inputs/R_base.json']:assert sha(run/name)==sha(BASE/name)
    assert read(run/'source_bundle.json')['files']==read(BASE/'source_bundle.json')['files']
    done=read(run/'completed.json');actual=read(run/'diagnostic_execution.json');result=read(run/'result.json');expected=deepcopy(m['config']);expected['params']=model_params(expected)
    assert done['months']==6000 and done['service_complete'] and actual['actual_config']==expected and actual['actual_disabled_rules']==['ownership'] and actual['ownership_input_events']==0 and actual['service_complete']
    assert result['identity']['disabled_rules']==['ownership'] and result['identity']['rollbacks']==[] and result['mode']=='S' and result['seed']==0
    assert not any(e['kind']=='ownership' for e in read(run/'inputs.json'))
    protocol=read(ROOT/m['diagnostic_protocol']);assert sha(ROOT/m['diagnostic_protocol'])==m['diagnostic_protocol_sha256'];assert sha(ROOT/protocol['reference_record'])==protocol['reference_record_sha256']
    assert sha(ROOT/protocol['config_snapshot'])==protocol['config_sha256'] and read(ROOT/protocol['config_snapshot'])==parent['config']
    assert sha(ROOT/protocol['calibration_profile'])==protocol['calibration_profile_sha256']
    before=read(BASE/'land_calibration.json');after=read(run/'land_calibration.json');assert before['profile']==after['profile'] and len(after['regions'])==10
    old_by={r['id']:r for r in before['regions']};regions=[]
    for item in after['regions']:
        old=old_by[item['id']];a=old['first50_month'];b=item['first50_month'];regions.append(dict(id=item['id'],name=item['name'],threshold=item['threshold'],target_year=item['target_year'],tolerance_months=item['tolerance_months'],split=item['split'],reference_month=a,off_month=b,reference_date=date(a),off_date=date(b),delta_months=b-a if a is not None and b is not None else None,reference_direct=old['direct_positive_before_first50'],off_direct=item['direct_positive_before_first50'],off_peak_share=item['peak_share']))
    monthly0=read(BASE/'land_calibration_monthly.json');monthly1=read(run/'land_calibration_monthly.json')
    for id in monthly0:
        for k in ['nodes','target','threshold','population_versions','months']:assert monthly0[id][k]==monthly1[id][k],(id,k)
    staging=run/'diagnostic_replay';staging.mkdir(exist_ok=True);original_read=benchmark.read
    def saved(p):
        if p.parent==ROOT/'tools/obsession_sim' and p.name in ['regional_targets.json','acceptance_spec.json']:return read(run/'inputs/registered_world'/p.name)
        return original_read(p)
    benchmark.read=saved
    try:inventory=benchmark.write_benchmarks(run,BASE,DOCS,staging)
    finally:benchmark.read=original_read
    for folder in [DOCS,staging]:
        for name in ['benchmarks.md','benchmarks.html']:
            p=folder/name;p.write_text(p.read_text(encoding='utf-8').replace('当前发布结果','参考版本2关闭领地回流诊断').replace('前版','参考版本2正常回流'),encoding='utf-8')
    validation=dict(status='complete_independent_diagnostic_not_current',reference_version=2,reference_run=str(BASE.relative_to(ROOT)),run=str(run.relative_to(ROOT)),months=6000,service_complete=True,only_ownership_disabled=True,s=.8,J=.1517,kernel_runtime_unchanged=True,world_graph_Rbase_own8_profile_exact=True,ten_region_threshold_population_exact=True,actual_ownership_calls=0,reference_record_sha256=protocol['reference_record_sha256'],result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),goods={})
    for good in ['coffee','tea','tobacco']:
        a=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));b=json.loads(gzip.decompress((BASE/f'annual_{good}.json.gz').read_bytes()));assert a['nodes']==b['nodes']==20893 and a['masked_nodes']==[] and a['origin']==b['origin'];assert len(a['frames'])==501 and a['frames'][0]['month']==0 and a['frames'][-1]['month']==5999
        assert a['owner_frames']==b['owner_frames']
        for key in ['frames','x_frames','fatigue_frames','owner_frames']:assert a[key][0]==b[key][0]
        validation['goods'][good]=dict(nodes=20893,frames=501,unmasked=True,all_owner_frames_exact=True,initial_state_exact=True);shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    plot_regions(regions);points=point_curves(run);channels=dict(reference2=channel_evidence(BASE),ownership_off=channel_evidence(run));analysis=read(DOCS/'reference2_ownership_analysis.json')
    comparison=dict(reference='参考版本2',reference_totals=read(REPLAY/'land_s080/benchmarks.json')['totals'],off_totals=inventory['totals'],regions=regions,point_spillover=points,channels=channels,reference_ownership_analysis=analysis['summary'],limitations=['Whole-channel intervention includes market/adj/contact and cross-good feedback; not per-event unique causal contribution.','Source node is maximum eligible hot-node witness; hazard uses aggregate hot owned population fraction.','Capital below20 is candidate-time gate before contact; actual old_x can already20+ after same-month contact.','old_x0 is not proof of first-ever ignition; unjudged/disabled K not passed.'])
    write(DOCS/'comparison.json',comparison);write(staging/'comparison.json',comparison)
    oldpage=REPLAY/'land_s080';shutil.copyfile(oldpage/'map.json.gz',staging/'map.json.gz');marker=read(oldpage/'marker_hover.json');oldver=marker['cache_version'];meta=read(run/'tradition_metadata.json');assert marker['market_names']==meta['market_names'];version=sha(run/'result.json')[:16]+'-ref2-ownership-off';marker.update(first_marker=meta['first_marker'],run=str(run.relative_to(ROOT)),result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),cache_version=version,semantics='Actual s.80 ownership-off latched marker dates; not reference2 normal dates');write(staging/'marker_hover.json',marker)
    text=(oldpage/'index.html').read_text(encoding='utf-8').replace(oldver,version);header=f'<header><h1>参考版本2对照：关闭领地回流</h1><p>仅ownership通道关闭；s=.80/J=.1517，商人、market、邻接、source/fatigue与世界历史事实保持。完整6000月三商品20893地点各501无mask帧。</p><p><a href="../reference_2/">参考版本2（正常回流/正式基准）</a> · <a href="effects.html">10区域与作用分析</a> · <a href="benchmarks.html?v={version}">原35＋8＋7完整对照</a></p><p>本页是独立诊断，不自动替代current。日期变化包括其他通道机会反馈，不把单一source见证当唯一原因。</p><p id="parameters"></p><p id="status">载入…</p><p id="precision"></p></header>';text=re.sub(r'<header>.*?</header>',header,text,flags=re.S);text=text.replace('<title>陆路校准s=.80完整模拟</title>','<title>参考版本2 ownership-off独立对照</title>');text=text.replace('s=.80；原s1减速20%；J=.1517；所有正常通道保留','s=.80/J=.1517；仅领地回流关闭；商人/市场/邻接及其它机制保留');(staging/'index.html').write_text(text,encoding='utf-8')
    for name in ['region_ownership_effect.png','return_spillover_curves.png','reference2_ownership_ledger.md','reference2_ownership_analysis.json']:shutil.copyfile(DOCS/name,staging/name)
    import html
    table='<table><tr><th>原区域/阈值</th><th>参考2正常</th><th>关闭回流</th><th>变化月</th></tr>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in [r['id']+' '+r['name']+' / '+str(r['threshold']),r['reference_date'],r['off_date'],r['delta_months'] if r['delta_months'] is not None else '未达变化'])+'</tr>' for r in regions)+'</table>'
    (staging/'effects.html').write_text('<!doctype html><meta charset="utf-8"><title>参考版本2回流作用</title><style>body{font:15px system-ui;max-width:1200px;margin:24px auto}td,th{border:1px solid #ccc;padding:8px}table{border-collapse:collapse;width:100%}img{width:100%}p{line-height:1.7}</style><h1>领地回流：首都跨市场补充/播种通道</h1><p><a href="./">对照动画</a> · <a href="../reference_2/">参考版本2正常基准</a> · <a href="benchmarks.html">完整35＋8＋7</a> · <a href="comparison.json">机器比较</a></p><p>参考2实际9684次Bernoulli成功后的inject调用，7847次正增量；其中7570次执行前0&lt;x&lt;20，157次x=0，120次x≥20。1837个茶零增量全部落开局f1 origin点；120次已热调用全部有前序同月contact。oldx0不等于首次ever、低热补充不自动称再点火。source是max-ID热源见证，hazard读全国非首都市场热人口占比，不扣源热、不直接写market_x，接收仍有满疲劳门禁。</p>'+table+'<img src="region_ownership_effect.png"><h2>Lisbon/London实际单点外溢</h2><p>以下为真实月度x，不替代区域半人口；purple rug为参考2 ownership正输入。本次关通道差异含market/contact/adj机会反馈，不是每次事件的独占净贡献。</p><img src="return_spillover_curves.png">',encoding='utf-8')
    validation.update(protection=protection(),cache_version=version,reference_totals=comparison['reference_totals'],off_totals=comparison['off_totals']);write(DOCS/'validation.json',validation);write(staging/'validation.json',validation)
    public=REPLAY/'ref2_ownership_off';public.mkdir(exist_ok=True)
    for p in staging.iterdir():
        if p.is_file():shutil.copyfile(p,public/p.name)
    print(json.dumps(dict(completed=True,reference2_kept_current=True,totals=comparison['off_totals'],regions=regions,url='http://127.0.0.1:8778/ref2_ownership_off/?autoplay=1'),ensure_ascii=False));return comparison

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',required=True);args=ap.parse_args();execute(ROOT/args.run)
if __name__=='__main__':main()
