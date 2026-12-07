"""Conditional local counterfactuals; actual FIFO schedule and outside edge values frozen."""
from pathlib import Path
from collections import defaultdict
import hashlib,json
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
TRACE=ROOT/'tmp/obsession_local_causal_trace_20261111'
OUT=ROOT/'docs/design/obsession/experiments/local_causal'

def main():
    m=json.loads((TRACE/'manifest.json').read_text(encoding='utf-8'));archive=np.load(TRACE/'trace.npz');d={key:archive[key] for key in archive.files};archive.close();events=json.loads((TRACE/'events.json').read_text(encoding='utf-8'))
    ids=m['ids'];index={v:j for j,v in enumerate(ids)};edges=m['edges'];edge_by={v:[k for k,e in enumerate(edges) if e[0]==v] for v in ids};cfg=m['actual_config'];p0=cfg['params']['p'];internal_rate=cfg['params']['internal_rate'];T=cfg['fixed']['local_excitable_T'];eps=cfg['fixed']['local_excitable_eps'];h=cfg['fixed']['local_excitable_h'];delta=cfg['fixed']['delta'];cut=1e-5
    bymonth=defaultdict(list)
    for e in events:
        if e['accepted']:bymonth[e['month']].append(e)
    source=index[7348];active=np.flatnonzero(d['source'][:,source]>0);source_start=int(active[0]);source_end=source_start+240
    # Source-like environment is an explicitly frozen measured summary, not a global policy.
    source_aff=float(np.median(d['affinity'][source_start:source_end,source]));source_B=float(np.median(d['B'][source_start:source_end,source]))
    source_range=[float(d['B'][source_start:source_end,source].min()),float(d['B'][source_start:source_end,source].max())]
    z=d['pre_x']/100;fat=d['pre_f'].copy();A=d['affinity']*d['policy']/(1+d['B'])
    for _ in range(round(1/h)):
        gg=z*(1-z)*(z-T);dz=A*np.maximum(gg,0)+d['ban']*(np.minimum(gg,0)-fat*z-d['B']*z/100.)
        z,fat=z+h*dz,fat+(h*eps)*(z-fat)
    rx=z*100;rx[rx<cut]=0;fat[(rx==0)&(fat<cut/100)]=0
    reaction_check=dict(x_max_error=float(np.max(np.abs(rx-d['react_x']))),f_max_error=float(np.max(np.abs(fat-d['react_f']))))
    assert reaction_check['x_max_error']<1e-10 and reaction_check['f_max_error']<1e-12,reaction_check
    def replay(center,start,end,variant):
        patch=m['neighborhoods'][str(center)];js=[index[v] for v in patch];pi={v:k for k,v in enumerate(patch)};n=len(patch);cj=pi[center]
        x=d['start_x'][start,js].copy();f=d['start_f'][start,js].copy();xx=[];ff=[];delivered=0.;center_delivered=0.
        center_events=[e for t in range(start,end) for e in bymonth[t] if e['node']==center]
        total_requested=sum(e['requested'] for e in center_events);served_months=[t for t in range(start,end) if d['serve_count'][t,index[center]]>0]
        smooth=total_requested/len(served_months) if served_months else 0.
        density=np.mean(d['serve_count'][start:end,js],axis=0)
        def apply(e):
            nonlocal delivered,center_delivered
            k=pi[e['node']];old=x[k];x[k]=min(100.,x[k]+e['requested']);delivered+=x[k]-old
            if e['node']==center:center_delivered+=x[k]-old
        for t in range(start,end):
            pending=[]
            for e in bymonth[t]:
                if e['node'] not in pi:continue
                if e['node']==center and variant in ('smooth','environment_smooth'):continue
                if e['node']==center and variant=='post_reaction':pending.append(e)
                else:apply(e)
            if variant in ('smooth','environment_smooth') and t in served_months:apply(dict(node=center,requested=smooth))
            aff=d['affinity'][t,js].copy();B=d['B'][t,js].copy();policy=d['policy'][t,js];ban=d['ban'][t,js]
            if variant in ('environment','environment_smooth'):aff[:]=source_aff;B[:]=source_B
            elif variant=='affinity_only':aff[:]=source_aff
            elif variant=='B_only':B[:]=source_B
            A=aff*policy/(1+B);z=x/100
            for _ in range(round(1/h)):
                g=z*(1-z)*(z-T);dz=A*np.maximum(g,0)+ban*(np.minimum(g,0)-f*z-B*z/100.)
                z,f=z+h*dz,f+h*eps*(z-f)
            x=z*100;x[x<cut]=0;f[(x==0)&(f<cut/100)]=0
            for e in pending:apply(e)
            for j in sorted(js,key=lambda j:d['serve_order'][t,j] if d['serve_order'][t,j]>=0 else 1e9):
                if not d['serve_count'][t,j]:continue
                v=ids[j];k=pi[v];old=x[k];Aserve=d['serve_A'][t,j];p=d['serve_p'][t,j]
                if variant in ('environment','environment_smooth','affinity_only','B_only'):
                    aa=source_aff if variant in ('environment','environment_smooth','affinity_only') else d['affinity'][t,j]
                    bb=source_B if variant in ('environment','environment_smooth','B_only') else d['serve_B'][t,j]
                    Aserve=aa*d['policy'][t,j]/(1+bb);p=p0*Aserve
                if variant=='coupling_density_compensation' and density[k]>0:p=p/density[k]
                I=(internal_rate*d['open_market'][t,j])*Aserve if old>=1 else 0.
                y=old+I;y+=d['source'][t,j]
                for eidx in edge_by[v]:
                    u=edges[eidx][1];value=x[pi[u]] if u in pi else d['edge_x'][t,eidx]
                    assert np.isfinite(value);y+=p*value
                y=min(100.,y);y=0. if y<cut else y
                if abs(y-old)>delta or (y==0 and old!=0):x[k]=y
            xx.append(x.copy());ff.append(f.copy())
        xx=np.asarray(xx);ff=np.asarray(ff);nj=[pi[v] for v in m['neighbors'][str(center)] if v in pi]
        hits={str(patch[k]):int(start+np.flatnonzero(xx[:,k]>=20)[0]) if np.any(xx[:,k]>=20) else None for k in nj}
        return dict(variant=variant,center=center,start=start,end=end,neighbors_hit20=sum(t is not None for t in hits.values()),neighbor_first20=hits,neighbor_max_x=float(xx[:,nj].max()),center_max_x=float(xx[:,cj].max()),center_months_ge20=int((xx[:,cj]>=20).sum()),offered_center_mass=float(total_requested),smooth_per_actual_center_service=float(smooth),all_patch_delivered_external_mass=float(delivered),center_delivered_external_mass=float(center_delivered),max_abs_x_difference_from_actual=float(np.max(np.abs(xx-d['end_x'][start:end,js]))),max_abs_f_difference_from_actual=float(np.max(np.abs(ff-d['end_f'][start:end,js]))),service_density_center=float(density[cj]),service_density_neighbor_minmax=[float(density[nj].min()),float(density[nj].max())])
    windows={}
    for center in [2708,381]:
        first=min(e['month'] for e in events if e['node']==center and e['accepted']);windows[str(center)]=(first,first+240)
    windows['source']=(source_start,source_end)
    windows['london_late']=(int((1683-1337)*12),int((1703-1337)*12))
    results=[];observed=[];full_validation=[]
    for center in [7348,2708,381]:
        rr=replay(center,0,6000,'actual');assert rr['max_abs_x_difference_from_actual']<1e-8 and rr['max_abs_f_difference_from_actual']<1e-10,rr;full_validation.append(rr)
    print('Full actual patch replay x/f validated',flush=True)
    for label,(start,end) in windows.items():
        center=7348 if label=='source' else 381 if label=='london_late' else int(label);js=[index[v] for v in m['neighborhoods'][str(center)]];nj=[index[v] for v in m['neighbors'][str(center)]]
        variants=['actual','environment','smooth','environment_smooth','affinity_only','B_only','post_reaction','coupling_density_compensation'] if label not in ('london_late','source') else ['actual']
        for variant in variants:
            result=replay(center,start,end,variant);result['window_label']=label
            if variant=='actual':assert result['max_abs_x_difference_from_actual']<1e-8 and result['max_abs_f_difference_from_actual']<1e-10,result
            results.append(result)
        j=index[center]
        observed.append(dict(label=label,center=center,start_year=1337+start/12,end_year=1337+end/12,center_affinity_range=[float(d['affinity'][start:end,j].min()),float(d['affinity'][start:end,j].max())],neighbor_B_reaction_range=[float(d['B'][start:end,nj].min()),float(d['B'][start:end,nj].max())],neighbor_Btea_range=[float(d['B_tea'][start:end,nj].min()),float(d['B_tea'][start:end,nj].max())],neighbor_Bwine_range=[float(d['B_wine'][start:end,nj].min()),float(d['B_wine'][start:end,nj].max())],neighbor_mean_monthly_adj=float(np.mean(d['adj'][start:end,nj])),neighbor_mean_monthly_internal=float(np.mean(d['internal'][start:end,nj])),neighbor_mean_monthly_local_delta=float(np.mean(d['react_x'][start:end,nj]-d['pre_x'][start:end,nj])),center_source_input=float(np.sum(d['source'][start:end,j])),center_accepted_external_delta=float(np.sum(d['external_delta'][start:end,j]))))
    OUT.mkdir(exist_ok=True)
    report=dict(format='obsession.local-conditional-counterfactual/1',trace_sha256=hashlib.sha256((TRACE/'trace.npz').read_bytes()).hexdigest(),full_actual_replay_validation=full_validation,reaction_x_f_check=reaction_check,source_environment=dict(affinity=source_aff,B=source_B,B_range=source_range,observed_months=[source_start,source_end]),assumptions=['Original accepted event times and requested doses fixed; eligibility/RNG not recomputed.','Outside patch edge values fixed at actual service-time values; patch neighbors use evolving branch values.','Actual service event times and target-relative order fixed. No queue or budget counterfactual.','Actual market-open aggregate fixed; member>=1 and environment scaling recomputed.','Smoothed input matches center offered total and uses actual center service months, but stays pre-reaction. Actual delivered mass can differ by clipping.','Environment uses frozen measured source affinity/B; actual local initial x/f, topology and outside boundary kept.','Coupling density compensation changes only per-service p by 1/observed service density; it is not an exact monthly-service schedule intervention.'],observed=observed,results=results)
    (OUT/'counterfactuals.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    for r in results:print(r['window_label'],r['variant'],r['neighbors_hit20'],round(r['neighbor_max_x'],3),round(r['max_abs_x_difference_from_actual'],12),flush=True)
if __name__=='__main__':main()
