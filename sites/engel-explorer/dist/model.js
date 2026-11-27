/* The only curve evaluator: interpolate the exported authoritative tick nodes. */
(function(root){
'use strict';
function evaluate(record,x){
 const points=record.breakpoints.map(Number),max=points.at(-1);
 if(!Number.isFinite(x)||x<points[0]||x>max)throw new RangeError('x outside exported range');
 const i=Math.min(points.length-2,points.findIndex((v,j)=>j>0&&x<=v)-1);
 const t=(x-points[i])/(points[i+1]-points[i]);
 const values=record.nodes_ticks[i].map((v,j)=>v+(record.nodes_ticks[i+1][j]-v)*t);
 const atNode=x===points[i]||x===points[i+1];
 const total=atNode?values.reduce((sum,v)=>sum+v,0):record.baseline_ticks*x;
 // Residual preserves the exported budget despite IEEE-754 summation noise.
 const last=record.baseline_class_values.map(Number).findLastIndex(v=>v>0);
 if(!atNode&&last>=0)values[last]=total-values.reduce((sum,v,j)=>sum+(j===last?0:v),0);
 return {values,total,shares:total>0?values.map(v=>v/total):null};
}
const api={evaluate,clamp:(x,max)=>Math.max(0,Math.min(max,x))};
if(typeof module!=='undefined')module.exports=api;else root.EngelModel=api;
})(typeof window!=='undefined'?window:globalThis);
