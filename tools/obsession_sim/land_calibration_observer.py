"""Read-only monthly regional calibration; original formal splits stay unchanged."""
from pathlib import Path
import base64, hashlib, json
import numpy as np
from .metrics import resolve_nodes
from .measurement import snapshot_met

class LandCalibrationObserver:
    def __init__(self,run,graph,profile):
        self.run=run;self.profile=profile;self.rows={}
        for target in profile['targets']:
            nodes=np.asarray(resolve_nodes(graph,target),dtype=int)
            assert target['threshold'] in (20,'positive') and len(nodes)>0
            self.rows[target['id']]=dict(target=target,nodes=nodes,months=[],shares=[],attained_population=[],total_population=[],hot_bits=[],population_versions=[dict(from_month=0,values=run.state.population[nodes].tolist())],_last_population=run.state.population[nodes].copy(),first50=None)
    def observe(self,month,values):
        for row in self.rows.values():
            target=row['target'];nodes=row['nodes'];x=values[target['good']][nodes];weights=self.run.state.population[nodes];hot=x>0 if target['threshold']=='positive' else x>=target['threshold'];attained=float(weights[hot].sum());total=float(weights.sum());met=snapshot_met(target,x,weights)
            if not np.array_equal(weights,row['_last_population']):row['population_versions'].append(dict(from_month=int(month),values=weights.tolist()));row['_last_population']=weights.copy()
            row['months'].append(int(month));row['shares'].append(attained/total if total>0 else 0.);row['attained_population'].append(attained);row['total_population'].append(total);row['hot_bits'].append(base64.b64encode(np.packbits(hot,bitorder='little').tobytes()).decode())
            if met and row['first50'] is None:row['first50']=int(month)
    def save(self,out,result):
        formal={r['id']:r for r in result['milestones']};summary=[];monthly={}
        for id,row in self.rows.items():
            target=row['target'];first=row['first50'];tm=round((target['target_year']-1337)*12);tol=target['tolerance_months'];err=first-tm if first is not None else None
            if id in formal:assert formal[id]['simulated_month']==first,(id,first,formal[id]['simulated_month'])
            nodes=set(row['nodes'].tolist());end=first if first is not None else len(row['months'])-1;events=[e for e in self.run.dose_inputs if e['good']=='coffee' and e['node'] in nodes and e['month']<=end and e['accepted'] and e['actual_delta']>0]
            summary.append(dict(id=id,name=target['name'],where=target['where'],threshold=target['threshold'],split=target['split'],calibration_role=target['calibration_role'],target_year=target['target_year'],tolerance_months=tol,first50_month=first,first50_year=1337+first/12 if first is not None else None,error_months=err,within_window=err is not None and abs(err)<=tol,early_before_window=err is not None and err < -tol,late_after_window=err is not None and err > tol,peak_share=max(row['shares'],default=0.),nodes=len(nodes),population_denominator_at_first50=row['total_population'][first] if first is not None else None,direct_positive_before_first50={k:sum(e['kind']==k for e in events) for k in ['contact','ownership','event']},first_direct_positive=min((e['month'] for e in events),default=None)))
            monthly[id]={k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in row.items() if not k.startswith('_')};monthly[id].update(bitorder='little',threshold=target['threshold'],measurement='Same-month actual threshold (positive means x>0) /current full population>=50%; no ever-hot and no population removal')
        sim=self.run.sims['coffee'];source=sim.origin_node;anchors=dict(origin_node=source,origin_month=sim.origin_month,source_location_first20=sim.threshold_arrival[20][source] if source is not None else None,source_region_first50=formal.get('coffee_0',{}).get('simulated_month'))
        value=dict(scope='User-authorized land-region calibration observation, original fit/holdout definitions preserved',profile=self.profile,anchors=anchors,months=len(next(iter(self.rows.values()))['months']),regions=summary,route_warning='No direct contact does not prove pure adjacency. Ownership/shared-market and paths outside a region can contribute.')
        (out/'land_calibration.json').write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (out/'land_calibration_monthly.json').write_text(json.dumps(monthly,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
        return value
