const path=require('node:path');
const local=p=>path.join(__dirname,p);
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const {evaluate,clamp}=require('./dist/model.js');
const data=JSON.parse(fs.readFileSync(local('../../docs/analysis/engel_curves/tables.json'),'utf8'));
test('site data matches source',()=>{let c={};vm.runInNewContext(fs.readFileSync(local('dist/data.js'),'utf8')+';this.data=ENGEL_DATA;',c);assert.deepEqual(JSON.parse(JSON.stringify(c.data)),data);});
test('all populations reproduce their nodes and conserve budget between them',()=>{
 for(const r of Object.values(data.populations)){
  assert.equal(r.breakpoints.length,17);
  for(const [i,x] of r.breakpoints.entries()){
   assert.deepEqual(evaluate(r,Number(x)).values,r.nodes_ticks[i]);
  }
  for(let k=0;k<=1600;k++){
   const x=k/160,a=evaluate(r,x);
   assert.ok(Math.abs(a.values.reduce((s,v)=>s+v,0)-r.baseline_ticks*x)<1e-6);
   assert.ok(a.values.every(v=>v>=-1e-8));
   if(a.total===0)assert.equal(a.shares,null);
   else assert.ok(Math.abs(a.shares.reduce((s,v)=>s+v,0)-1)<1e-12);
  }
 }
});
test('bounds and zero basket',()=>{assert.equal(clamp(11,10),10);assert.equal(clamp(-1,10),0);assert.throws(()=>evaluate(data.populations.nobles,NaN),RangeError);assert.throws(()=>evaluate(data.populations.nobles,10.1),RangeError);assert.equal(evaluate(data.populations.tribesmen,10).shares,null);});

test('local file assets are complete and have no network loading',()=>{
 const html=fs.readFileSync(local('dist/index.html'),'utf8');
 const assets=[...html.matchAll(/(?:src|href)="([^"]+)"/g)].map(m=>m[1]);
 assert.ok(assets.length>=4);
 for(const asset of assets){assert.ok(!/^(?:https?:|\/\/|data:)/.test(asset));assert.ok(fs.existsSync(local('dist/'+asset)));}
 for(const file of ['index.html','app.js','model.js','data.js','style.css']){
  const text=fs.readFileSync(local('dist/'+file),'utf8');
  assert.ok(!/\bfetch\s*\(|XMLHttpRequest|WebSocket|https?:\/\/|@import|type="module"/.test(text),file+' requires network or module loading');
 }
});

test('linked views retain hover selection and handle zero budgets',()=>{
 const elements={};
 for(const id of ['pop','x','slider','point','chartHint','chart','barChart','pieChart','cards'])elements[id]={value:'',innerHTML:'',textContent:'',selectedOptions:[{textContent:'贵族'}],handlers:{},attrs:{},setAttribute(k,v){this.attrs[k]=v;},addEventListener(k,v){this.handlers[k]=v;},getBoundingClientRect(){return {left:0,width:800,height:400};}};
 const c={document:{getElementById:id=>{assert.ok(elements[id],id);return elements[id];}},EngelModel:require('./dist/model.js'),ENGEL_DATA:data};
 vm.createContext(c);vm.runInContext(fs.readFileSync(local('dist/app.js'),'utf8'),c);
 assert.ok(elements.chart.innerHTML.includes('polyline'));
 for(const id of ['barChart','pieChart'])assert.ok(elements[id].innerHTML.includes('x = 1.000'));
 elements.chart.handlers.pointermove({pointerType:'mouse',clientX:422.5});
 assert.equal(elements.x.value,'5.000');
 for(const id of ['barChart','pieChart'])assert.ok(elements[id].innerHTML.includes('x = 5.000'));
 elements.x.onchange({target:{value:'0.625'}});assert.equal(elements.x.value,'0.625');assert.ok(elements.point.textContent.includes('-37.5%'));
 elements.chart.onkeydown({key:'End',preventDefault(){}});assert.equal(elements.x.value,'10.000');assert.ok(elements.point.textContent.includes('+900%'));
 elements.chart.handlers.pointermove({pointerType:'mouse',clientX:422.5});
 assert.equal(elements.chart.handlers.pointerleave,undefined);
 assert.deepEqual(Object.keys(elements.barChart.handlers),[]);
 elements.pop.handlers.change({target:{value:'burghers'}});assert.equal(elements.x.value,'5.000');
 elements.slider.oninput({target:{value:'0'}});
 assert.ok(elements.chart.innerHTML.includes('polyline'));
 for(const id of ['barChart','pieChart'])assert.ok(elements[id].innerHTML.includes('无消费占比'));
 elements.pop.handlers.change({target:{value:'tribesmen'}});
 assert.ok(elements.chart.innerHTML.includes('零商品支出'));
 for(const id of ['barChart','pieChart'])assert.ok(!elements[id].innerHTML.includes('<svg'));
 const html=fs.readFileSync(local('dist/index.html'),'utf8');assert.ok(!html.includes('ratioTypes'));assert.ok(html.includes('id="barChart"')&&html.includes('id="pieChart"'));
});
