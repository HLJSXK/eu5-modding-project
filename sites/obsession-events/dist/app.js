"use strict";
const {events, definitions, scripts, concepts} = window.SOL_OBSESSION_EVENTS_DATA;
const $ = s => document.querySelector(s);
const byId = new Map(events.map(e => [e.id,e]));
const key = "sol.obsession.review.v1";
let reviews = {}, persistent = true;
try { reviews = JSON.parse(localStorage.getItem(key)) || {}; }
catch { persistent = false; }
let lang = "zh", table = false, cat = "", good = "", selected = events[0]?.id;
let raw = false, sort = -1, direction = 1, results = [], timer;
const audits = new Set();
const categories = {
  historical_dhe:["旗舰历史 DHE","Historical DHE"], generic:["通用事件","Generic"],
  legacy:["传承事件","Legacy"], situation_core:["局势/核心","Core"]
};
const goods = {coffee:["咖啡","Coffee"],tea:["茶","Tea"],tobacco:["烟草","Tobacco"],shared:["跨商品","Shared"]};
const statuses = [["未审","Unreviewed"],["通过","Approved"],["数值待调","Balance"],["文案待改","Copy"],["待重构","Rework"]];
const typeNames = {
  estate_privilege:["阶层特权","Estate privilege"],government_reform:["政府改革","Government reform"],
  cabinet_action:["内阁行动","Cabinet action"],building:["建筑","Building"],parliament_issue:["议会议题","Parliament issue"],
  modifier:["静态修正","Static modifier"],demand:["市场需求","Demand"],law:["法律","Law"],policy:["政策","Policy"],advance:["革新","Advance"]
};
const flags = {hidden:["隐藏","Hidden"],fire_only_once:["仅一次","Once"],major:["重大","Major"],
  minor:["次要","Minor"],orphan:["独立","Orphan"],historical_option:["历史选项","Historical"],fallback:["Fallback","Fallback"],exclusive:["互斥","Exclusive"]};
const t = (zh,en) => lang === "en" ? en : zh;
const esc = s => String(s ?? "").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;");
const plain = o => o ? (lang === "both" ? [o.zh,o.en].filter(Boolean).join(" / ") : o[lang]) || o.key || "" : "";
const position = o => o.source_file + ":" + o.line_number;
const review = e => reviews[e.id] || {status:0,note:""};
const marked = () => events.filter(e => review(e).status || review(e).note.trim());
const btn = (act,v,html,on=false,cls="") => `<button type="button" class="${cls}" data-act="${act}" data-v="${esc(v)}" aria-pressed="${on}">${html}</button>`;
const dot = g => `<i class="dot ${g}"></i>`;
const badge = (text,c="") => `<span class="badge ${c}">${text}</span>`;
const code = str => `<pre>${esc(str)}</pre>`;
const fold = (label,str) => str ? `<details><summary>${esc(label)}</summary>${code(str)}</details>` : "";
const duration = d => Object.entries(d || {}).map(([u,v]) => esc(v) + t(({years:" 年",months:" 个月",weeks:" 周",days:" 天"})[u]," "+u)).join(" ");
const flagList = o => Object.keys(flags).filter(k=>o[k]).map(k=>badge(t(...flags[k]),"gold")).join("");

function markup(text="", language=lang) {
  let out = "", depth = 0, pos = 0;
  const tokens = /\\n|\n|#(?:bold|[YGREPTL])(?=\s)|#!|\[[^\]\n]+\]/g;
  for (const m of text.matchAll(tokens)) {
    out += esc(text.slice(pos,m.index));
    const s = m[0];
    if (s === "#!") { if (depth) { out += "</span>"; depth--; } }
    else if (s.startsWith("#")) { out += '<span class="tag-'+s.slice(1)+'">'; depth++; }
    else if (s.startsWith("[")) {
      const concept = concepts[s.slice(1,-1).split("|")[0]];
      out += '<span class="token" title="'+esc(s)+'">'+esc(concept?.[language] || plain(concept) || s)+'</span>';
    }
    else out += "<br>";
    pos = m.index + s.length;
  }
  return out + esc(text.slice(pos)) + "</span>".repeat(depth);
}
function loc(o, literal=false) {
  if (!o) return "";
  return (lang === "both" ? ["zh","en"] : [lang]).map(l => {
    const value = literal ? o["raw_"+l] : o[l];
    return `<span lang="${l === "zh"?"zh-CN":"en"}" title="${esc(o.key)}" class="translation${literal?" literal":""}">${literal?esc(o.key+'  "' + value + '"'):markup(value || o.key,l)}</span>`;
  }).join("");
}
function allEffects(e) { return [...e.immediate_effects,...e.after_effects,...e.options.flatMap(o=>o.effects)]; }
const tests = [
  ["含历史选项","Historical choice",e=>e.options.some(o=>o.historical_option)],
  ["含选项条件","Gated choice",e=>e.options.some(o=>o.trigger)],
  ["含解锁内容","Unlocks",e=>allEffects(e).some(f=>f.refs.some(r=>/^(unlock_|grant_|add_policy)/.test(r.action)))],
  ["单选项","Single choice",e=>e.options.length===1],
  ["隐藏事件","Hidden",e=>e.hidden],
  ["已标待优化","Needs work",e=>review(e).status>=2]
];
const index = new Map(events.map(e => {
  const parts = [e];
  for (const f of allEffects(e)) {
    parts.push(...f.refs.map(r=>definitions[r.key]), ...f.scripts.map(k=>scripts[k]));
    for (const r of f.refs) {
      for (const link of definitions[r.key]?.linked || []) {
        for (const nested of link.effects) {
          parts.push(...nested.refs.map(x=>definitions[x.key]), ...nested.scripts.map(k=>scripts[k]));
        }
      }
    }
  }
  return [e.id, JSON.stringify(parts).toLowerCase().replaceAll("\\n"," ").replace(/\s+/g," ")];
}));
const paths = {
  download:"M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",
  detail:"M3 4h18v16H3zM9 4v16M5.5 8h1M5.5 12h1m6-4h5m-5 4h5m-5 4h3",
  table:"M3 4h18v16H3zM3 9h18M3 14h18M9 9v11m6-11v11",
  filter:"M3 6h18M6 12h12m-9 6h6",
  edit:"m4 16 12-12 4 4L8 20H4zM14 6l4 4",
  scroll:"M6 4h12a3 3 0 0 1 3 3v2h-4M6 4a3 3 0 0 0-3 3v2h4M7 7v11m10-11v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2h10v2a2 2 0 0 0 2 2M10 9h4m-4 3h4"
};
const icon = name => `<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name]}"/></svg>`;

function controls() {
  document.documentElement.lang = t("zh-CN","en");
  $("h1").textContent = t("SOL 痴迷事件图鉴与审阅工作台","SOL Obsession Event Review");
  $("#counts").innerHTML = [
    [events.length,t("事件","events")],[events.reduce((a,e)=>a+e.options.length,0),t("选项","options")],
    ...Object.keys(categories).map((c,i)=>[events.filter(e=>e.category===c).length, i?t(...categories[c]):"DHE"])
  ].map(([n,s])=>`<span><b>${n}</b> ${s}</span>`).join("");
  $("#controls").innerHTML = '<div class="seg">'+[["zh","中文"],["en","EN"],["both","双语"]].map(([l,s])=>btn("lang",l,s,l===lang)).join("")+
    '</div><div class="seg">'+btn("view","detail",icon("detail")+t("精审视图","Detail"),!table)+btn("view","table",icon("table")+t("总览对比表","Compare"),table)+'</div>'+
    btn("export","", icon("download")+t("导出审阅清单 (Markdown)","Export Markdown")+' <span id="marked"></span>',false,"export");
  $(".export").title = t("导出审阅清单 (Markdown)","Export all marked events as Markdown");
  $("#marked").textContent = marked().length;
  $("#query").placeholder = t("搜索 ID、标题、选项、修正、脚本…","Search ID, text, modifiers, script…");
  $("#query").setAttribute("aria-label",$("#query").placeholder);
  for (const [id,items,field,value,title] of [
    ["cats",categories,"category",cat,t("分类","Category")],["goods",goods,"commodity",good,t("商品","Goods")]]) {
    $("#"+id).innerHTML = '<small>'+title+'</small>'+btn(id,"",t("全部","All"),!value)+Object.entries(items)
      .filter(([k])=>events.some(e=>e[field]===k)).map(([k,s])=>btn(id,k,(id==="goods"?dot(k):"")+t(...s),value===k)).join("");
  }
  $("#audits").innerHTML = '<small>'+icon("filter")+t("审阅筛选","Audit")+'</small>'+
    tests.map(([zh,en],i)=>btn("audit",i,t(zh,en),audits.has(i))).join("")+
    btn("reset","",t("重置筛选","Reset"),false,"reset")+'<span id="match"></span>';
}
function directory() {
  $("#listhead").innerHTML = `<strong>${t("事件目录","Catalogue")} <b>${results.length}</b></strong><small>↑ ↓ &nbsp;${t("切换事件","Navigate")}</small>`;
  $("#list").innerHTML = results.map(e=>{
    const r = review(e);
    return btn("choose",e.id,`<span class="row"><code>${esc(e.id)}</code><i title="${t(...statuses[r.status])}" class="status s${r.status}"></i></span>
      <span class="itemtitle">${loc(e.title) || esc(e.id)}</span>
      <span class="row mini">${dot(e.commodity)}${t(...goods[e.commodity])} <span>${e.category==="historical_dhe"?"DHE":t(...categories[e.category])}</span>
      ${r.note?"✎":""}<small>${e.options.length} ${t("选项","options")}</small></span>`,selected===e.id,"entry");
  }).join("");
  reveal();
}
function reveal(){
  const item = $('#list [aria-pressed=true]');
  if (item) {
    const list = $("#list"), y = item.offsetTop - list.scrollTop;
    if (y<0) list.scrollTop+=y;
    else if (y+item.offsetHeight>list.clientHeight) list.scrollTop+=y+item.offsetHeight-list.clientHeight;
  }
}
function sourceName(s) {
  if (s.kind==="dhe") return t("动态历史事件","Dynamic historical event");
  if (s.kind==="event") return t("事件链","Event chain");
  if (s.kind==="situations") return t("局势月度抽取","Monthly situation draw");
  return s.chain[0]==="four_yearly_country_pulse"?t("四年国家脉冲","Four-year country pulse"):t("月度脉冲 · 分期检查","Monthly pulse · rotating check");
}
function source(s){
  const summary = sourceName(s) + (s.weight?" · "+t("权重 ","weight ")+s.weight+"/"+s.total_weight:"") +
    (s.delay ? " · "+t("延迟 ","delay ")+duration(s.delay):"");
  return fold(summary, [position(s),s.chain.join(" → "),...s.guards,s.dispatch].join("\n"));
}
function windowLabel(e) {
  const d=e.dynamic_historical_event;
  return d ? [d.tags.join(" / "),d.from+" – "+d.to,t("月概率 ","Monthly chance ")+d.monthly_chance+"%"].join("  ·  ") : "";
}
function refCard(r, compact=false) {
  const d=definitions[r.key];
  if (!d) return badge(esc(r.key),"warn");
  const action = r.action.startsWith("remove_")?t("移除","Remove"):r.action.startsWith("add_")?t("添加","Add"):
    r.action.startsWith("grant_")?t("授予","Grant"):r.action.startsWith("revoke_")?t("撤销","Revoke"):
    r.action.startsWith("lock_")?t("锁定","Lock"):t("解锁","Unlock");
  const heading = action+" · "+t(...(typeNames[d.kind] || [d.kind,d.kind]));
  if(compact) return heading+" "+esc(plain(d.name));
  return `<div class="definition">
    <div class="row">${badge(heading,"gold")} ${duration(r.duration)} ${r.guards.length?badge(t("有条件","Conditional")):""}</div>
    <strong>${loc(d.name,raw)}</strong>
    ${code(d.stats.join("\n"))}
    ${Object.keys(d.constants).length?'<div class="constants">'+Object.entries(d.constants).map(([k,v])=>esc(k)+" = "+esc(v)).join("<br>")+'</div>':""}
    ${d.linked.map(l=>'<h4>'+t(...({on_debate_passed:["议案通过后","On passage"],on_debate_failed:["议案未通过","On failure"]}[l.phase]||[l.phase,l.phase]))+'</h4>'+effects(l.effects)).join("")}
    ${fold(t("定义","Definition")+" · "+r.key,[position(d),...r.guards,d.raw].join("\n"))}</div>`;
}
function effects(items) {
  return items.map(f=>{
    const context=f.context.map(c=>loc(c)).join(" → ");
    let summary = loc(f.summary);
    if (f.refs.length && !f.scripts.length) summary="";
    const details = f.scripts.map(k=>position(scripts[k])+"\n"+scripts[k].raw).join("\n\n");
    const mutations = f.scripts.flatMap(k=>scripts[k].variables.map(v=>v.raw));
    return `<div class="effect">${context?'<div class="muted">'+context+'</div>':""}
      ${summary?'<div class="result">'+summary+(duration(f.duration)?" · "+duration(f.duration):"")+'</div>':""}
      ${f.follow_up.map(id=>byId.has(id)?btn("jump",id,"→ "+esc(id)+" "+esc(plain(byId.get(id).title))):esc(id)).join("")}
      ${f.refs.map(r=>refCard(r)).join("")}
      ${fold(t("脚本变量变更","Script variable changes")+" · "+mutations.length,mutations.join("\n"))}
      ${fold(t("脚本效果","Scripted effects")+" · "+f.scripts.length,details)}
    </div>`;
  }).join("");
}
function option(o,i){
  const a=o.ai;
  return `<section class="choice">
    <div class="row"><b class="letter">${String.fromCharCode(65+i)}</b>${flagList(o)}${o.trigger?badge(t("条件限定","Gated"),"warn"):""}
      <span class="ai" title="${esc(a?.kind)}">${a?"AI · "+esc(a.base)+(a.factors.length?" *":""):t("AI 未指定","AI unspecified")}</span></div>
    <h3>${loc(o.name,raw)}</h3>
    ${o.trigger?'<h4>'+t("选项条件","Choice conditions")+'</h4>'+code(o.trigger):""}
    ${o.custom_tooltips.map(x=>'<p class="tip">'+loc(x,raw)+'</p>').join("")}
    ${effects(o.effects)}
    ${a?'<div class="weight"><code>'+esc(a.kind)+'</code> · '+t("基础权重 ","Base weight ")+esc(a.base)+a.factors.map(f=>'<div>'+esc(f.operations.join(", "))+code(f.condition)+'</div>').join("")+'</div>':""}
    ${fold(t("选项脚本","Option script"),o.raw)}
  </section>`;
}
function reader(){
  const e=byId.get(selected), article=$("article");
  article.scrollTop=0;
  $("footer").hidden=!e;
  if (!e) { article.innerHTML=empty(); return; }
  const conditions = e.conditions.length ? e.conditions : e.firing_sources[0]?.conditions || [];
  article.innerHTML=`
    <div class="hero ${e.commodity}">
      <div class="row"><code>${esc(e.id)}</code>${badge(t(...categories[e.category]),"gold")}
      ${badge(dot(e.commodity)+t(...goods[e.commodity]))}${flagList(e)}</div>
      <h2>${loc(e.title,raw)||esc(e.id)}</h2>
      <div class="file" title="${esc(position(e))}">${esc(position(e).split("/").pop())} · ${esc(e.type)}</div>
      <div class="sources">${e.firing_sources.map(source).join("")}</div>
      ${windowLabel(e)?'<div class="window">'+esc(windowLabel(e))+'</div>':""}
    </div>
    <div class="story">
      <div class="row"><h4>${icon("scroll")}${t("事件描述","Description")}</h4>
        ${btn("raw","",raw?t("格式化文本","Formatted"):t("本地化原文","Raw localization"),raw,"minor")}</div>
      ${e.desc.map(d=>fold(t("描述条件","Description trigger"),d.condition)+'<p>'+loc(d.text,raw)+'</p>').join("")}
      ${e.historical_info?'<div class="history"><b>'+t("史实背景","Historical context")+'</b>'+loc(e.historical_info,raw)+'</div>':""}
    </div>
    <section class="logic">
      <div><h4>${e.trigger?t("触发条件","Conditions"):t("来源条件","Dispatch conditions")}</h4>
      ${conditions.length?'<ul>'+conditions.map(c=>'<li>'+loc(c)+'</li>').join("")+'</ul>':
      '<p class="muted">'+t("见触发来源中的脚本限制。","See guards in the firing source.")+'</p>'}
      ${fold("trigger",e.trigger)}${fold("weight_multiplier",e.weight_multiplier)}</div>
      <div><h4>${t("即时效果","Immediate effects")}</h4>
        ${effects(e.immediate_effects)||'<p class="muted">'+t("未定义即时效果","No immediate effects")+'</p>'}
        ${fold("immediate",e.immediate)}
        ${e.after?'<h4>'+t("后续效果","After")+'</h4>'+effects(e.after_effects)+fold("after",e.after):""}
      </div>
    </section>
    <h3 class="sectiontitle">${t("事件选项","Options")} <b>${e.options.length}</b></h3>
    <div class="choices">${e.options.map(option).join("")}</div>
    ${fold(t("完整事件脚本","Full event script")+" · "+position(e), e.raw)}
  `;
  reviewBar(e);
}
function reviewBar(e){
  const r=review(e);
  $("footer").innerHTML=`<div class="row"><strong>${icon("edit")}${t("审阅","Review")}</strong>
    ${statuses.map((s,i)=>btn("status",i,t(...s),i===r.status,"s"+i)).join("")}
    <small id="saved">${persistent?t("本机保存","Local storage"):t("仅本次会话，请导出","Session only · export")}</small></div>
    <textarea rows="1" aria-label="${t("审阅备注","Review notes")}" placeholder="${t("记录数值、文案或触发逻辑问题…","Add a review note…")}">${esc(r.note)}</textarea>`;
}
function save(changes){
  const e=byId.get(selected);
  reviews[selected]={...review(e),...changes};
  try { localStorage.setItem(key,JSON.stringify(reviews)); persistent=true; }
  catch { persistent=false; }
  $("#saved").textContent=persistent?t("已保存至本机","Saved locally"):t("仅本次会话，请导出","Session only · export");
  $("#marked").textContent=marked().length;
  if ("status" in changes && audits.has(5) && changes.status<2) render();
  else {
    directory();
    document.querySelectorAll("footer button").forEach(b=>b.setAttribute("aria-pressed",Number(b.dataset.v)===review(e).status));
  }
}
function empty(){
  return '<div class="empty">'+t("没有符合条件的事件","No matching events")+btn("reset","",t("重置筛选","Reset filters"))+'</div>';
}
function brief(o){
  return o.effects.map(f=>{
    const ref=f.refs.map(r=>refCard(r,true)).join(" · ");
    const guard = f.context.map(c=>esc(plain(c))).join(" → ");
    return (guard?guard+" · ":"")+(ref || markup(plain(f.summary)))+(duration(f.duration)?" · "+duration(f.duration):"");
  }).join(" / ");
}
function columns(e){
  return [e.id,t(...categories[e.category]),t(...goods[e.commodity]),plain(e.title),
    windowLabel(e) || [e.firing_sources.map(sourceName).join(", "),...(e.conditions.length?e.conditions.slice(-3):e.firing_sources[0]?.conditions?.slice(0,2)||[]).map(plain)].join(" · "),
    e.options.length,e.options.map(o=>plain(o.name)).join(" "),t(...statuses[review(e).status])];
}
function overview(){
  const headers=[["ID","ID"],["分类","Category"],["商品","Goods"],["标题","Title"],["触发摘要 / DHE 窗口","Trigger / DHE window"],["选项数","Count"],["选项一览","Choices and effects"],["审阅状态","Review"]];
  const rows=results.map(e=>[e,columns(e)]);
  if(sort>=0) rows.sort((a,b)=>direction*String(a[1][sort]).localeCompare(String(b[1][sort]),t("zh-CN","en"),{numeric:true}));
  $("#overview").innerHTML=rows.length?`<table><thead><tr>${headers.map((h,i)=>'<th>'+btn("sort",i,t(...h)+(sort===i?(direction===1?" ↑":" ↓"):" ↕"),sort===i)+'</th>').join("")}</tr></thead>
  <tbody>${rows.map(([e,c])=>`<tr data-act="jump" data-v="${esc(e.id)}">
    <td>${btn("jump",e.id,esc(c[0]))}</td><td>${esc(c[1])}</td><td>${dot(e.commodity)}${esc(c[2])}</td>
    <td><strong>${loc(e.title)}</strong></td><td>${esc(c[4])}</td><td>${c[5]}</td>
    <td>${e.options.map((o,i)=>'<div class="compare"><b>'+String.fromCharCode(i+65)+' · '+loc(o.name)+'</b><div>'+brief(o)+'</div></div>').join("")}</td>
    <td class="s${review(e).status}"><i class="status"></i>${c[7]}</td></tr>`).join("")}</tbody></table>`:empty();
}
function render(){
  const q=$("#query").value.toLowerCase().trim().replace(/\s+/g," ");
  results=events.filter(e=>(!cat||e.category===cat)&&(!good||e.commodity===good)&&
    (!q||index.get(e.id).includes(q)||review(e).note.toLowerCase().includes(q))&&[...audits].every(i=>tests[i][2](e)));
  if(!results.some(e=>e.id===selected)) selected=results[0]?.id;
  controls();
  $("#match").textContent=t("匹配 ","Matched ")+results.length+" / "+events.length;
  $("#catalog").hidden=$("#reader").hidden=table;
  $("#overview").hidden=!table;
  if(table) overview();
  else {directory();reader();}
}
function reset(){
  cat=good=$("#query").value="";
  audits.clear();
}
function choose(id){
  selected=id;
  directory();reader();
  if (matchMedia("(max-width:760px)").matches) $("#reader").scrollIntoView();
}
function report(){
  const lines=["# "+t("SOL 痴迷事件审阅清单","SOL Obsession review"),"",
    t("已标记 ","Marked ")+marked().length+" / "+events.length,""];
  for(const e of marked()){
    const r=review(e);
    lines.push("## "+plain(e.title)+" · `"+e.id+"`","",
      "- **"+t(...statuses[r.status])+"** · "+t(...categories[e.category])+" · "+t(...goods[e.commodity]),
      "- `"+position(e)+"`","",...r.note.trim().split("\n").map(line=>"> "+line),"");
  }
  return lines.join("\n");
}
function download(){
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob(["\uFEFF",report()],{type:"text/markdown;charset=utf-8"}));
  a.download="SOL-obsession-review-"+new Date().toISOString().slice(0,10)+".md";
  document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
  $("#message").textContent=t("已导出 ","Exported ")+marked().length+t(" 条审阅记录"," reviews");
  $("#message").hidden=false;
  clearTimeout(timer);timer=setTimeout(()=>$("#message").hidden=true,2400);
}
document.addEventListener("click",ev=>{
  const b=ev.target.closest("[data-act]");
  if(!b)return;
  const {act,v}=b.dataset, i=Number(v);
  switch(act){
    case "lang":lang=v;break;
    case "view":table=v==="table";break;
    case "cats":cat=v;break;
    case "goods":good=v;break;
    case "audit":if(audits.has(i))audits.delete(i);else audits.add(i);break;
    case "reset":reset();break;
    case "choose":return choose(v);
    case "status":return save({status:i});
    case "export":return download();
    case "raw":raw=!raw;return reader();
    case "sort":direction=sort===i?-direction:1;sort=i;return overview();
    case "jump":
      if(!results.some(e=>e.id===v))reset();
      table=false;selected=v;break;
  }
  render();
});
document.addEventListener("input",ev=>{
  if(ev.target.id==="query")render();
  if(ev.target.matches("textarea"))save({note:ev.target.value});
});
document.addEventListener("keydown",ev=>{
  if(table || ev.altKey || ev.ctrlKey || ev.metaKey || ev.target.matches("input,textarea,select") || !["ArrowUp","ArrowDown"].includes(ev.key))return;
  ev.preventDefault();
  const next=results[results.findIndex(e=>e.id===selected)+(ev.key==="ArrowUp"?-1:1)];
  if(next)choose(next.id);
});
render();
