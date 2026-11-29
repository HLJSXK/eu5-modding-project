"""Post-run world-repair diagnostics; no simulation or scientific-state writes."""
import base64,gzip,json
from pathlib import Path
import numpy as np
from .metrics import resolve_nodes
ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def enrich(comparison,run,old,meta,graph,timeline):
    comparison['world_repair']=True;comparison['old_reference']='J018 world data and R qualification definition reference; parameters exactly unchanged, combined repair not isolated to tobacco'
    comparison['contacts']['source_semantics']='All goods marker source. New world residency records and host-local R eligibility affect coffee/tea/tobacco; not a parameter change.'
    inputs=read(run/'inputs.json');contacts=read(run/'contact_signal_diagnostics.json')['records'];data=json.loads(gzip.decompress((run/'annual_tobacco.json.gz').read_bytes()));months=[v['month'] for v in data['frames']]
    base=read(run/'inputs/R_base.json')['snapshot'];population=np.array([base['locations'][n]['population'] for n in graph.names])
    stages=np.array([np.frombuffer(v['stages'].encode(),dtype='u1') for v in data['frames']]);hot=stages>=100
    targets=read(run/'inputs/registered_world/regional_targets.json')['targets'];coverage={}
    for target in targets:
        if target['good']!='tobacco':continue
        nodes=resolve_nodes(graph,target);weights=population[nodes];total=float(weights.sum());shares=hot[:,nodes]@weights/total if total else np.zeros(len(months));hits=np.flatnonzero(shares>=.5)
        coverage[target['id']]=dict(nodes=len(nodes),population_denominator=total,months=months,shares=shares.tolist(),peak=float(shares.max()),peak_month=months[int(shares.argmax())],first_annual_observed_half=months[int(hits[0])] if len(hits) else None,precision='Annual endpoint population-weighted x>=20, full original selector including origin population. Formal threshold/date may differ and remains the frozen metric.')
    comparison['tobacco_population_coverage_annual']=coverage
    tob=[v for v in inputs if v['good']=='tobacco'];positive=[v for v in tob if v['accepted'] and v['actual_delta']>0]
    first=positive[0] if positive else None;first_contact=next((v for v in contacts if v['good']=='tobacco' and v['accepted'] and v['actual_delta']>0),None)
    def describe(row):
        if row is None:return None
        out=dict(row);out['target_name']=graph.names[row['node']];state,_=timeline.at(row['month']);owner=int(state.owner[row['node']]);out['target_country']=timeline.country_names[owner] if owner>=0 else None
        source=row.get('source') or {}
        if 'resident' in source:out['resident_country']=timeline.country_names[source['resident']]
        if 'node' in source:out['source_location']=graph.names[source['node']]
        if 'market' in source:out['source_or_reverse_destination_market_id']=timeline.market_names[source['market']]
        return out
    first_detail=describe(first)
    if first_detail and first_contact:first_detail['merchant_record']=dict(first_contact,source_market_ids=[timeline.market_names[j] for j in first_contact['source_markets']])
    welser=[]
    facts={f['id']:f for f in timeline.facts}
    for row in inputs:
        ids=[v for v in (row.get('source') or {}).get('facts',[]) if 'welser' in v]
        if not ids or not row['accepted'] or row['actual_delta']<=0:continue
        if len(welser)<12:welser.append(dict(event=describe(row),fact_ids=ids,within_evidence_window=all(facts[v]['start_month']<=row['month']<facts[v]['end_month'] for v in ids)))
    comparison['tobacco_source_and_spread']=dict(first_actual_positive=first_detail,positive_injections=len(positive),positive_target_nodes=len({v['node'] for v in positive}),all_attempts=len(tob),first_by_kind={k:describe(next((v for v in positive if v['kind']==k),None)) for k in ('contact','ownership','event')},first_positive_residency_facts=(first.get('source') or {}).get('facts',[]) if first else [],actual_source_records_are_simulation=True,welser_examples=welser,static_eligibility_is_not_first_actual_date=True)
    comparison['world_identity']=dict(new_world_hash=read(run/'run_started.json')['world_hash'],old_world_hash=read(old/'run_started.json')['world_hash'],new_runtime=read(run/'run_started.json')['runtime_hash'],old_runtime=read(old/'run_started.json')['runtime_hash'],parameters_equal=read(run/'run_started.json')['config']==read(old/'run_started.json')['config'])
