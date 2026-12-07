"""Package calendar-FIFO replay at a new URL; old replay assets are immutable."""
from pathlib import Path
import gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'tmp/obsession_calendar_accuracy_20261111'
OUT=ROOT/'docs/design/obsession/experiments/calendar_accuracy'
SITE=OUT/'replay'
OLD=ROOT/'docs/design/obsession/experiments/parameter_tuning/replay'
def main():
    validation=json.loads((RUN/'validation.json').read_text(encoding='utf-8'));assert validation['monthly_frontier_complete'] and not validation['budget_enforced']
    shared=json.loads(gzip.decompress((OLD/'map.json.gz').read_bytes()));shared['customs']={}
    for good in ('coffee','tea','tobacco'):
        d=json.loads(gzip.decompress((SITE/(good+'.json.gz')).read_bytes()));assert len(d['frames'])==len(d['x_frames'])==len(d['fatigue_frames'])==501
        assert [f['month'] for f in d['frames']]==list(range(0,6000,12))+[5999]
        shared['customs'][good]=dict(nodes=d['custom_nodes'],values=d['custom_values'])
        if good=='coffee':shared['coffee_origin']=d['origin']
        (SITE/('baseline_'+good+'.json.gz')).write_bytes((OLD/(good+'.json.gz')).read_bytes())
    (SITE/'map.json.gz').write_bytes(gzip.compress(json.dumps(shared,separators=(',',':')).encode(),mtime=0))
    html=(ROOT/'tools/obsession_sim/parameter_replay.html').read_text(encoding='utf-8')
    replacements={
      '真实地图 · 慢传播回放':'按月完整结算 · 真实地图回放',
      '真实地图 · 慢传播动态回放':'按月完整结算 · 真实地图回放',
      '推荐 p=.008 / T=.10':'新：不限流 / 逐月统计',
      '直接基线 p=.024 / T=.20':'旧：限流 / 分片统计',
      '推荐：p=.008 · T=.10':'按月完整：p=.008 · T=.10',
      '基线：p=.024 · T=.20':'旧限流：p=.008 · T=.10',
      '此回放不是游戏实机录屏，历史与预算尚未验收。':'此为离线实图模拟。新模式每月一轮FIFO原地结算、完整月聚合；U只诊断，不作调度限制。历史目标仍需验收。',
      '旧基线仅保存强度档位和量化疲劳，没有连续x；悬浮只显示x区间。色块采用相同档位便于比较。':'旧限流模式也提供真实量化x/f。两模式p/T/ε/β不变；新版取消U限流、改为完整月聚合。',
      '推荐模式提供量化连续x；旧p024基线只有强度档位。':'新旧模式均提供量化连续x/f；新入队于下一月处理，不在同月反复传播。'
    }
    for old,new in replacements.items():assert old in html,old;html=html.replace(old,new)
    (SITE/'index.html').write_text(html,encoding='utf-8')
    validation['comparison']='calendar_fifo + aggregate_slices1 + event_country_slice1 versus preserved old budgeted_fifo + aggregate_slices12; same p=.008/T=.10/eps=.002/beta0'
    validation['files']={p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in SITE.iterdir() if p.name!='validation.json'}
    (SITE/'validation.json').write_text(json.dumps(validation,indent=2),encoding='utf-8');print(SITE/'index.html');print([(p.name,p.stat().st_size) for p in SITE.iterdir()])
if __name__=='__main__':main()
