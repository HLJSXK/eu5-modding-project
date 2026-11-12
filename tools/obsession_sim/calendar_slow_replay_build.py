"""Package one slowdown candidate against the current unlimited monthly baseline."""
from pathlib import Path
import argparse,gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'docs/design/obsession/experiments/calendar_accuracy/replay'
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--name',required=True);args=parser.parse_args();assert all(c.isalnum() or c=='_' for c in args.name)
    hazard=args.name.startswith('hazard_');run=ROOT/(('tmp/obsession_calendar_hazard_' if hazard else 'tmp/obsession_calendar_slow_')+args.name+'_20261111');site=ROOT/('docs/design/obsession/experiments/calendar_slowdown/'+args.name+'/replay');m=json.loads((run/'manifest.json').read_text(encoding='utf-8'));v=json.loads((run/'validation.json').read_text(encoding='utf-8'));assert not v['budget_enforced'] and v['monthly_frontier_complete']
    p=m['actual_config']['params']['p'];T=m['actual_config']['fixed']['local_excitable_T'];shared=json.loads(gzip.decompress((BASE/'map.json.gz').read_bytes()));shared['customs']={}
    for good in ['coffee','tea','tobacco']:
        d=json.loads(gzip.decompress((site/(good+'.json.gz')).read_bytes()));assert len(d['frames'])==501;shared['customs'][good]=dict(nodes=d['custom_nodes'],values=d['custom_values'])
        if good=='coffee':shared['coffee_origin']=d['origin']
        (site/('baseline_'+good+'.json.gz')).write_bytes((BASE/(good+'.json.gz')).read_bytes())
    (site/'map.json.gz').write_bytes(gzip.compress(json.dumps(shared,separators=(',',':')).encode(),mtime=0))
    html=(ROOT/'tools/obsession_sim/parameter_replay.html').read_text(encoding='utf-8')
    changes={
      '真实地图 · 慢传播回放':'逐月不限流 · 降速参数回放',
      '真实地图 · 慢传播动态回放':'逐月不限流 · 降速参数回放',
      '推荐 p=.008 / T=.10':f'降速候选 p={p:g} / T={T:g}',
      '直接基线 p=.024 / T=.20':'月度不限流基线 p=.008 / T=.10',
      '推荐：p=.008 · T=.10':f'降速候选：p={p:g} · T={T:g}',
      '基线：p=.024 · T=.20':'月度基线：p=.008 · T=.10',
      '此回放不是游戏实机录屏，历史与预算尚未验收。':'两模式均按月完整FIFO结算、全量月聚合、不限U。仅p/T不同，ε=.002/β0不变。此为离线实图模拟，历史仍需校准。',
      '旧基线仅保存强度档位和量化疲劳，没有连续x；悬浮只显示x区间。色块采用相同档位便于比较。':'当前不限流月度基线同样提供真实量化x/f；不是旧限流模式，也不是p024试验。',
      '推荐模式提供量化连续x；旧p024基线只有强度档位。':'两模式均有同精度真实x/f；均不限流、逐月统计，仅比较参数降速效果。'
    }
    for a,b in changes.items():assert a in html,a;html=html.replace(a,b)
    if hazard:
        c=m['actual_config']['params']['lambda_contact'];o=m['actual_config']['params']['lambda_ownership']
        html=html.replace(f'降速候选 p={p:g} / T={T:g}',f'远距降速 λ商人={c:g} / λ回流={o:g}').replace('月度不限流基线 p=.008 / T=.10','月度基线 λ商人=28.18 / λ回流=222.72')
        html=html.replace(f'降速候选：p={p:g} · T={T:g}',f'远距候选：p={p:g} · T={T:g} · λ商人={c:g} · λ回流={o:g}').replace('月度基线：p=.008 · T=.10','月度基线：p=.008 · T=.10 · λ商人=28.18 · λ回流=222.72')
        html=html.replace('仅p/T不同，ε=.002/β0不变。','本方案只改变远距触发风险率，p=.008/T=.10/ε=.002/β0不变；不保证所有陆地前沿同比减速。')
        html=html.replace('仅比较参数降速效果。','比较远距风险率变化，不能据此宣称K1通过。')
    (site/'index.html').write_text(html,encoding='utf-8');v.update(candidate=args.name,baseline='calendar_accuracy p=.008/T=.10',parameters=dict(p=p,T=T,eps=.002,beta=0),files={f.name:dict(bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in site.iterdir() if f.name!='validation.json'})
    (site/'validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8');print(site/'index.html')
if __name__=='__main__':main()
