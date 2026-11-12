import pytest
from .measurement import snapshot_met, measurement_spec

def row(**kw):
    return dict(names=["a", "b"], threshold=20, **kw)

def test_dynamic_simultaneous():
    assert snapshot_met(row(),[20,0],[9,1])
    assert not snapshot_met(row(),[20,0],[1,9])
    assert not snapshot_met(row(),[20,0],[1,2])
    assert not snapshot_met(row(),[0,20],[2,1])

def test_zero_any_all():
    assert not snapshot_met(row(),[20,20],[0,0])
    assert snapshot_met(row(operator="any_location"),[20,0],[0,0])
    assert not snapshot_met(row(operator="all_locations"),[20,0],[1,1])
    assert snapshot_met(row(operator="all_locations"),[20,20],[1,1])

def test_invalid_metadata():
    with pytest.raises(ValueError): measurement_spec(row(operator="bad"))
    with pytest.raises(ValueError): measurement_spec(dict(row(),where={"region":"x"}))
    with pytest.raises(ValueError): measurement_spec(row(operator="any_location",aggregation="current_population_weighted_median"))
    with pytest.raises(ValueError): measurement_spec(row(aggregation="bad"))
    assert measurement_spec(dict(names=["a"],threshold="positive"))["semantics"] == "model_contact_proxy"


def test_observer_integration():
    import numpy as np
    from .test_structural import chain_world, CONFIG, SPEC
    from .structural import StructuralRun
    from .worlds import Timeline
    from .acceptance import RunMetrics
    g,state=chain_world()
    run=StructuralRun(g,Timeline(g,[state]),CONFIG,SPEC,end_month=1)
    target=dict(id="a",good="coffee",where={"region":"chain"},threshold=20,target_year=1400,tolerance_months=120,grade="B",split="fit")
    legacy=RunMetrics(g,[target]); explicit=RunMetrics(g,[dict(target,operator="population_share")])
    values={good:np.zeros(9) for good in ("coffee","tea","tobacco")}
    means={good:np.zeros(1) for good in values}
    for month, hot in enumerate(([0,1,2,3],[4,5,6,7],[0,1,2,3,4])):
        values["coffee"][:]=0; values["coffee"][hot]=20
        legacy.observe(month,run,(means,means,means,values));explicit.observe(month,run,(means,means,means,values))
    assert legacy.arrivals == explicit.arrivals == {"a":2}
    with pytest.raises(ValueError): RunMetrics(g,[target,target])
    with pytest.raises(KeyError): RunMetrics(g,[{**{k:v for k,v in target.items() if k != "where"},"names":["not-a-real-location"]}])
    zero=RunMetrics(g,[dict(target,operator="any_location")]);run.state.population[:]=0
    zero.observe(4,run,(means,means,means,values))
    assert zero.arrivals == {"a":4}
    assert not zero.arrival_unseeded["a"]


def test_report_diagnostic_isolation():
    import numpy as np
    from .test_structural import chain_world, CONFIG, SPEC
    from .structural import StructuralRun
    from .worlds import Timeline
    from .acceptance import RunMetrics
    g,state=chain_world();run=StructuralRun(g,Timeline(g,[state]),CONFIG,SPEC,end_month=1)
    t=dict(id="diagnostic",good="coffee",names=[g.names[0]],operator="any_location",threshold="positive",target_year=1400,tolerance_months=120,grade="B",split="fit",diagnostic_only=True)
    metrics=RunMetrics(g,[t]);values={good:np.zeros(9) for good in ("coffee","tea","tobacco")};means={good:np.zeros(1) for good in values}
    metrics.observe(0,run,(means,means,means,values));assert not metrics.arrivals
    values["coffee"][0]=1;metrics.observe(1,run,(means,means,means,values))
    for sim in run.sims.values(): sim.month_U.append(0)
    report=metrics.report(run)
    assert report["fit_within_tol"] is None and report["within_tol"] is None and report["p_unseeded"] is None
    assert report["milestones"][0]["measurement"]["semantics"]=="model_contact_proxy"
    assert not report["milestones"][0]["scored"]
