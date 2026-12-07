"""Make a lazy, single-mode offline page from the no-expiry observation bundle."""
from pathlib import Path
import base64
import gzip
import json
import re
import sys

if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')

ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'docs/design/obsession/experiments/single_wave_playback'

def main():
    html=(FOLDER/'no_expiry.html').read_text(encoding='utf-8')
    match=re.search(r'<script type="application/json" id="latest-goods">(.*?)</script>',html,re.S)
    bundle=json.loads(gzip.decompress(base64.b64decode(match.group(1))))
    def tag(key,value):
        encoded=base64.b64encode(gzip.compress(json.dumps(value,ensure_ascii=False,separators=(',',':')).encode('utf-8'))).decode('ascii')
        return '<script type="application/json" id="'+key+'">'+encoded+'</script>'
    tags=tag('lazy-shared',{'worlds':bundle['worlds'],'geometry':bundle['geometry']})
    for good in ('coffee','tea','tobacco'):
        tags+=tag('lazy-'+good,bundle['goods']['noexpiry_'+good])
    html=html[:match.start()]+tags+html[match.end():]
    start=html.index("<script>addEventListener('DOMContentLoaded',async()=>{const b=")
    end=html.index('</script>',start)+len('</script>')
    script='''<script>addEventListener('DOMContentLoaded',async()=>{const box=document.createElement('div');box.style='padding:16px;background:#e8f0ed;color:#173b35;font-size:17px;position:sticky;top:0;z-index:50';box.innerHTML='无商品截止 · 单波不续期 · S×R seed0 · 仅拟合集　<select id="lazy-good"><option value="coffee">咖啡</option><option value="tea">茶</option><option value="tobacco">烟草</option></select>　<span id="lazy-status">解压咖啡…</span><br>国别时钟保留；未加入本地强化；1837是观察结束非关窗。旧模式：<a href="country_ebb.html">百年窗国别退潮</a> · <a href="counterfactual.html">前次多波</a> · <a href="world_playback.html">统一退潮</a>';document.body.prepend(box);document.title='无商品截止全球传播回放';document.querySelector('h1').textContent=document.title;async function decode(id){const text=document.getElementById(id).textContent;const b=Uint8Array.from(atob(text),c=>c.charCodeAt(0));return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).json();}const shared=await decode('lazy-shared');let first=true;let busy=false;async function load(){if(busy)return;busy=true;const sel=document.getElementById('lazy-good');sel.disabled=true;document.getElementById('lazy-status').textContent='载入中…';const month=first?2496:pbFrame().month;const view={...pbView};const p=await decode('lazy-'+sel.value);p.world_frames=shared.worlds;p.graph_meta.geometry=shared.geometry;pbLoad(p);pbView=view;pbSeekMonth(month);first=false;sel.disabled=false;busy=false;document.getElementById('lazy-status').textContent='年度帧 · 拖动年份 / 播放';}document.getElementById('lazy-good').addEventListener('change',load);await load();});</script>'''
    html=html[:start]+script+html[end:]
    dest=FOLDER/'no_expiry_light.html';dest.write_text(html,encoding='utf-8');print(dest, dest.stat().st_size)

if __name__=='__main__':
    main()
