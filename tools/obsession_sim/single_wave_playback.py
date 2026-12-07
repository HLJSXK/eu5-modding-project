"""Bundle latest single-wave fit-only seed-0 replays using the existing map viewer."""
from pathlib import Path
import json
import gzip
import base64
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'docs/design/obsession/experiments/single_wave_playback'

def main(counterfactual=False, country_ebb=False, no_expiry=False):
    source = ROOT/'tmp/obsession_single_wave_playback_20261111/replays'
    binding=json.loads((source.parent/'binding.json').read_text(encoding='utf-8'))
    protocol=json.loads((ROOT/'docs/design/obsession/experiments/single_wave_fit_protocol.json').read_text(encoding='utf-8'))
    assert binding['fit_only'] and binding['seed']==0 and binding['frozen_hash']==protocol['frozen_hash'] and binding['runtime_hash']==protocol['runtime_hash']
    payloads = {}
    for good in ('coffee', 'tea', 'tobacco'):
        paths = list(source.glob('*_S_0_*_'+good+'.json'))
        if len(paths) != 1:
            raise ValueError('Expected exactly one latest seed-0 replay: '+good)
        p = json.loads(paths[0].read_text(encoding='utf-8'))
        p['title'] = '最新单波痴迷全球回放 · '+good+' · S×R seed 0 · 拟合2026-11-04'
        p['note'] += ' 最新单波统一退潮完整选定配置；seed 0仅为明确代表种子，非最佳种子。年度帧；2026-11-11补录回放，未重拟合，未部署。'
        assert all(w[1]-w[0] == 1200 for w in p['structural']['waves'])
        worlds=[]
        previous=None
        for state in p.get('world_frames', []):
            state={k:state[k] for k in ('month','owner','market','group_labels') if k in state}
            signature=json.dumps({k:v for k,v in state.items() if k!='month'},sort_keys=True)
            if signature!=previous:
                worlds.append(state)
                previous=signature
        p['world_frames']=worlds
        payloads[good] = p
    if counterfactual:
        off_root=ROOT/'tmp/obsession_uniform_ebb_off_20261111'
        manifest=json.loads((off_root/'manifest.json').read_text(encoding='utf-8'))
        assert manifest['parent_frozen_hash']==protocol['frozen_hash'] and manifest['overlay']=={'fixed.uniform_ebb':False} and manifest['params']==binding['params']
        for good in ('coffee','tea','tobacco'):
            paths=list((off_root/'replays').glob('*_S_0_*_'+good+'.json'))
            assert len(paths)==1
            replay=json.loads(paths[0].read_text(encoding='utf-8'))
            replay['title']='关闭统一退潮对照 · '+good+' · seed0 · 未重新拟合'
            replay['note']+=' 仅关闭uniform_ebb，恢复国家时钟、多波和续期；不是重新拟合结果。'
            states=[]
            previous=None
            for state in replay['world_frames']:
                state={k:state[k] for k in ('month','owner','market','group_labels') if k in state}
                signature=json.dumps({k:v for k,v in state.items() if k!='month'},sort_keys=True)
                if signature!=previous:
                    states.append(state)
                    previous=signature
            assert states==payloads['coffee']['world_frames'], 'counterfactual world snapshots differ'
            replay['world_frames']=states
            payloads['off_'+good]=replay
    if country_ebb:
        third=ROOT/'tmp/obsession_single_wave_country_ebb_20261111'
        manifest=json.loads((third/'manifest.json').read_text(encoding='utf-8'))
        assert manifest['parent_frozen_hash']==protocol['frozen_hash'] and manifest['overlay']=={'fixed.uniform_ebb':False,'fixed.allow_wave_reopen':False}
        for good in ('coffee','tea','tobacco'):
            paths=list((third/'replays').glob('*_S_0_*_'+good+'.json'))
            assert len(paths)==1
            replay=json.loads(paths[0].read_text(encoding='utf-8'))
            assert len(replay['structural']['waves'])==1
            replay['title']='单波、各国自然退潮 · '+good+' · seed0 · 未重新拟合'
            replay['note']+=' 禁止新波和国家续期；百年窗口只停传播，国家时钟自然衰退。'
            replay['world_frames']=payloads['coffee']['world_frames']
            payloads['country_'+good]=replay
    if no_expiry:
        folder=ROOT/'tmp/obsession_no_wave_expiry_20261111'
        manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
        assert manifest['difference_from_country_ebb']=={'fixed.disable_wave_expiry':True}
        for good in ('coffee','tea','tobacco'):
            paths=list((folder/'replays').glob('*_S_0_*_'+good+'.json'))
            assert len(paths)==1
            replay=json.loads(paths[0].read_text(encoding='utf-8'))
            assert len(replay['structural']['waves'])==1 and replay['structural']['waves'][0][1] is None
            replay['title']='无商品截止 · '+good+' · seed0 · 国别时钟保留'
            replay['note']+=' 商品波持续开放（结束月null）；观察截至1837，不是1837关窗；仍有国别退潮，不含本地强化。'
            replay['world_frames']=payloads['coffee']['world_frames']
            payloads['noexpiry_'+good]=replay
    template = (ROOT/'docs/design/obsession/experiments/immunity_lock_viz.html').read_text(encoding='utf-8')
    template=template.replace('<head>', '<head><style>#pb-sidebar,#legacy-experiments,.grid,.charts,#legacy-reference{display:none!important}.pb-grid{grid-template-columns:minmax(0,1fr)!important}.pb-top>label:first-child{display:none!important}#playback>p{display:none!important}.sub{display:none!important}</style>')
    template=template.replace('扩散模拟工作台','最新单波全球回放')
    esc = lambda d: json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    shared_worlds=payloads['coffee']['world_frames']
    shared_geometry=payloads['coffee']['graph_meta']['geometry']
    for replay in payloads.values():
        replay.pop('world_frames',None)
        replay['graph_meta'].pop('geometry',None)
    bundle={'goods':payloads,'worlds':shared_worlds,'geometry':shared_geometry}
    extra = ''
    extra += '<script type="application/json" id="latest-goods">'+base64.b64encode(gzip.compress(json.dumps(bundle,ensure_ascii=False,separators=(',',':')).encode('utf-8'))).decode('ascii')+'</script>'
    extra += '''<script>addEventListener('DOMContentLoaded',async()=>{const b=Uint8Array.from(atob(document.getElementById('latest-goods').textContent),c=>c.charCodeAt(0));const stream=new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'));const bundle=await new Response(stream).json();const all=bundle.goods;for(const p of Object.values(all)){p.world_frames=bundle.worlds;p.graph_meta.geometry=bundle.geometry;}const box=document.createElement('div');box.style='padding:16px;background:#e8f0ed;color:#173b35;font-size:18px;position:sticky;top:0;z-index:50';box.innerHTML='2026-11-04 最新单波拟合 · S×R seed 0 · 仅拟合集（留出地点已屏蔽）　商品：<select id="latest-good"><option value="coffee">咖啡</option><option value="tea">茶</option><option value="tobacco">烟草</option></select>　年度帧；播放/暂停与年份拖条见地图下方';document.body.prepend(box);document.title='最新单波全球回放';const h=document.querySelector('h1');if(h)h.textContent='最新单波全球回放';const load=()=>{const p=all[document.getElementById('latest-good').value];pbLoad(p);const start=p.structural.waves[0]?.[0]||0;pbSeekMonth(Math.max(0,start-24));};document.getElementById('latest-good').addEventListener('change',load);load();});</script>'''
    if counterfactual:
        extra=extra.replace('const load=()=>{const p=all[document.getElementById(\'latest-good\').value];pbLoad(p);const start=p.structural.waves[0]?.[0]||0;pbSeekMonth(Math.max(0,start-24));};', 'let first=true;const load=()=>{const month=first?2496:pbFrame().month;const view={...pbView};const good=document.getElementById(\'latest-good\').value;const off=document.getElementById(\'latest-mechanism\').value===\'off\';pbLoad(all[(off?\'off_\':\'\')+good]);pbView=view;pbSeekMonth(month);first=false;};')
        extra=extra.replace('年度帧；播放/暂停与年份拖条见地图下方', '统一退潮：<select id="latest-mechanism"><option value="off">关（恢复国家时钟、多波/续期）</option><option value="on">开（原拟合机制）</option></select>　相同参数seed0；关闭版未重拟合')
        extra=extra.replace("document.getElementById('latest-good').addEventListener('change',load);load();", "document.getElementById('latest-good').addEventListener('change',load);document.getElementById('latest-mechanism').addEventListener('change',load);load();")
        extra=extra.replace('最新单波全球回放','统一退潮开关全球对照').replace('2026-11-04 最新单波拟合','沿用2026-11-04选定参数的机制对照')
    if counterfactual:
        template=template.replace('最新单波全球回放','全球传播回放')
    if country_ebb:
        extra=extra.replace('<option value="off">关（恢复国家时钟、多波/续期）</option>', '<option value="country">关统一退潮、单波无续期（新）</option><option value="off">关统一退潮、允许多波（前次误开）</option>')
        extra=extra.replace("const off=document.getElementById('latest-mechanism').value==='off';pbLoad(all[(off?'off_':'')+good]);", "const mode=document.getElementById('latest-mechanism').value;pbLoad(all[(mode==='off'?'off_':mode==='country'?'country_':'')+good]);")
    if no_expiry:
        extra=extra.replace('<option value="country">', '<option value="noexpiry">无商品截止、单波（新观察版）</option><option value="country">')
        extra=extra.replace("mode==='country'?'country_':''", "mode==='country'?'country_':mode==='noexpiry'?'noexpiry_':''")
        extra=extra.replace('相同参数seed0；关闭版未重拟合','相同参数seed0；保留国别时钟，不含本地强化；观察至1837非关窗')
    OUT.mkdir(exist_ok=True)
    (OUT/('no_expiry.html' if no_expiry else 'country_ebb.html' if country_ebb else 'counterfactual.html' if counterfactual else 'world_playback.html')).write_text(template.replace('</body>',extra+'</body>'),encoding='utf-8')
    print(OUT/('no_expiry.html' if no_expiry else 'country_ebb.html' if country_ebb else 'counterfactual.html' if counterfactual else 'world_playback.html'))

if __name__ == '__main__':
    import sys
    main(any(x in sys.argv for x in ('--counterfactual','--country-ebb','--no-expiry')), any(x in sys.argv for x in ('--country-ebb','--no-expiry')), '--no-expiry' in sys.argv)
