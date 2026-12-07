"""Observation neutrality and relay-summary boundary checks."""
from copy import deepcopy
import numpy as np
from .test_structural import chain_world, CONFIG, SPEC
from .structural import StructuralRun
from .worlds import Timeline
from .acceptance import RunMetrics
from .channel_dose_report import relay_summary

def test_milestone_observer_preserves_trajectory():
    trajectories=[];logs=[]
    for enabled in (False,True):
        g,state=chain_world();run=StructuralRun(g,Timeline(g,[state]),deepcopy(CONFIG),SPEC,end_month=120,seed=4)
        run.sims['coffee'].open_wave();run.sims['coffee'].inject(0,28,'event',{'fixture':'neutrality'})
        target=dict(id='city',good='coffee',names=[g.names[0]],threshold=20,target_year=1400,tolerance_months=120,grade='B',split='fit',diagnostic_only=True)
        observer=RunMetrics(g,[target]);observer.kind='milestones_only'
        original=run.metrics.observe;trace=[]
        def observe(month,r,diagnostics):
            original(month,r,diagnostics)
            before=(r.tobacco_possession_seen,len(r.inputs_this_month))
            if enabled:observer.observe(month,r,diagnostics)
            assert before==(r.tobacco_possession_seen,len(r.inputs_this_month))
            trace.append(np.concatenate([np.asarray(r.sims[good].x) for good in ('coffee','tea','tobacco')]))
        run.metrics.observe=observe;run.run();trajectories.append(np.asarray(trace));logs.append(run.event_log)
    np.testing.assert_array_equal(*trajectories);assert logs[0]==logs[1]

def test_relay_window_and_contiguous_hot():
    row=dict(nodes=[1,2],source_start=1,x=[[0,0],[30,30],[30,0],[30,30],[30,30]])
    result=relay_summary('1',row,[])
    assert result['first_all_neighbors_hot_month']==1
    assert result['longest_all_neighbors_hot_months']==2
    assert result['neighbors_in_first480']==1
