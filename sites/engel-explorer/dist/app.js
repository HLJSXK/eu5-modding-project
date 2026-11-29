'use strict';
const $=id=>document.getElementById(id),colors=['#338b74','#d5a044','#8773b7'],names=['必需','日用','奢侈'];
const MAX=ENGEL_DATA.range[1];
const buying=x=>`${(x-1)*100>=0?'+':''}${Number(((x-1)*100).toFixed(1))}%`;
let state={pop:'nobles',x:1};
const fmt=n=>(n/ENGEL_DATA.scale).toLocaleString('zh-CN',{maximumFractionDigits:5}),pct=n=>(n*100).toFixed(3)+'%';
function setX(x){if(!Number.isFinite(x)){render();return;}state.x=EngelModel.clamp(x,MAX);render();}
function render(){
 const r=ENGEL_DATA.populations[state.pop],data=EngelModel.evaluate(r,state.x);
 $('x').value=state.x.toFixed(3);$('slider').value=state.x;$('point').textContent='x = '+state.x.toFixed(3)+'（'+buying(state.x)+'）';
 $('chartHint').textContent='在线图悬停或触控点击选择购买力，下方条形图与饼图同步更新；离开图表保留位置。方向键调整，Home / End 跳至边界。';
 $('chart').setAttribute('aria-label',`${$('pop').selectedOptions[0].textContent}，购买力${state.x.toFixed(3)}，总支出${fmt(data.total)}。左右键调整。`);
 $('cards').innerHTML=names.map((name,j)=>`<article class="card" style="--color:${colors[j]}"><small>${name}消费</small><strong>${fmt(data.values[j])}</strong><span>${data.shares?pct(data.shares[j])+' 的预算':'无占比 · 零总支出'}</span></article>`).join('')+`<article class="card"><small>总支出 · B × x</small><strong>${fmt(data.total)}</strong><span>${r.baseline_ticks?'预算核对：三类合计 = '+fmt(data.total):'零基准篮子 · 无实际资金含义'}</span></article>`;
 renderRatios(data);
 const chart=$('chart');
 if(!r.baseline_ticks){chart.innerHTML='<div class="empty"><span>—</span><b>零商品支出</b><span>总预算为零，不定义消费占比</span></div>';return;}
 const W=800,H=400,L=65,R=20,T=20,B=48,w=W-L-R,h=H-T-B,px=x=>L+w*x/MAX;
 let body='';
 const max=r.baseline_ticks*MAX,py=y=>T+h*(1-y/max);
 for(let i=0;i<=5;i++){let y=T+h*i/5;body+=`<line x1="${L}" x2="${W-R}" y1="${y}" y2="${y}" stroke="#e8ece2"/><text x="${L-12}" y="${y+4}" text-anchor="end">${fmt(max*(1-i/5))}</text><text x="${px(i*MAX/5)}" y="${H-22}" text-anchor="middle">${i*MAX/5}</text>`;}
  body+=`<path d="M ${px(0)} ${py(0)} L ${px(MAX)} ${py(max)}" fill="none" stroke="#35483d" stroke-dasharray="6 6" stroke-width="2"/>`;
  names.forEach((name,j)=>{body+=`<polyline points="${r.nodes_ticks.map((v,i)=>`${px(Number(r.breakpoints[i]))},${py(v[j])}`).join(' ')}" fill="none" stroke="${colors[j]}" stroke-width="3"/>`;body+=`<circle cx="${px(state.x)}" cy="${py(data.values[j])}" r="5" fill="${colors[j]}" stroke="#fff" stroke-width="2"/>`;});
 body+=`<line x1="${px(state.x)}" x2="${px(state.x)}" y1="${T}" y2="${T+h}" stroke="#4b6350" stroke-dasharray="3 4"/><text x="${L+w/2}" y="${H-1}" text-anchor="middle">购买力 x · 资金 / 基础篮子支出</text>`;
 chart.innerHTML=`<svg viewBox="0 0 ${W} ${H}" aria-hidden="true">${body}</svg>`;
}
function renderRatios(data){
 const label=`x = ${state.x.toFixed(3)}（${buying(state.x)}）`;
 for(const id of ['barChart','pieChart'])$(id).setAttribute('aria-label',`${label}，${data.shares?names.map((n,j)=>n+pct(data.shares[j])).join('，'):'零支出，无占比'}`);
 if(!data.shares){for(const id of ['barChart','pieChart'])$(id).innerHTML='<div class="empty"><span>—</span><b>零支出，无消费占比</b><span>请选择有资金的非零基础篮子</span></div>';return;}
 let offset=0,bar=`<text x="20" y="35">${label} · 100%预算</text>`;
 data.shares.forEach((v,j)=>{bar+=`<rect x="${20+offset*460}" y="70" width="${v*460}" height="65" fill="${colors[j]}"/>`;if(v>.14)bar+=`<text x="${20+(offset+v/2)*460}" y="108" text-anchor="middle" style="fill:white">${pct(v)}</text>`;bar+=`<text x="20" y="${175+j*30}" style="fill:${colors[j]}">${names[j]} ${pct(v)}</text>`;offset+=v;});
 $('barChart').innerHTML=`<svg viewBox="0 0 500 270" aria-hidden="true">${bar}</svg>`;
 let angle=-Math.PI/2,pie=`<text x="20" y="35">${label} · 消费构成</text>`;
 data.shares.forEach((v,j)=>{if(v<=0)return;const end=angle+v*Math.PI*2,cx=150,cy=155,r=95;if(v>.999999)pie+=`<circle cx="${cx}" cy="${cy}" r="${r}" fill="${colors[j]}"/>`;else pie+=`<path d="M ${cx} ${cy} L ${cx+r*Math.cos(angle)} ${cy+r*Math.sin(angle)} A ${r} ${r} 0 ${v>.5?1:0} 1 ${cx+r*Math.cos(end)} ${cy+r*Math.sin(end)} Z" fill="${colors[j]}" stroke="#fffef9" stroke-width="2"/>`;pie+=`<text x="280" y="${110+j*40}" style="fill:${colors[j]}">${names[j]} ${pct(v)}</text>`;angle=end;});
 $('pieChart').innerHTML=`<svg viewBox="0 0 500 270" aria-hidden="true">${pie}</svg>`;
}
$('pop').addEventListener('change',e=>{state.pop=e.target.value;render();});
$('slider').oninput=e=>setX(Number(e.target.value));$('x').onchange=e=>{if(e.target.value.trim()===''){render();return;}setX(Number(e.target.value));};
$('chart').addEventListener('pointermove',e=>{if(e.pointerType==='mouse')point(e);});
$('chart').addEventListener('click',point);
function point(e){let box=$('chart').getBoundingClientRect();let scale=Math.min(box.width/800,box.height/400),left=box.left+(box.width-800*scale)/2;setX(Math.round(EngelModel.clamp(((e.clientX-left)/scale-65)/715*MAX,MAX)*1000)/1000);}
$('chart').onkeydown=e=>{let x=state.x;if(e.key==='ArrowRight')x+=.01;else if(e.key==='ArrowLeft')x-=.01;else if(e.key==='Home')x=0;else if(e.key==='End')x=MAX;else return;e.preventDefault();setX(Math.round(x*1000)/1000);};
render();
