import numpy as np
import pytest
from .coverage_diagnostics import summarize,validate_target

def test_spatial_reach_does_not_imply_simultaneous_coverage():
    q=np.array([[30000,0],[0,30000]],dtype=np.uint16);weights=np.ones((2,2));r=summarize(q,weights,np.array([0,12]))
    assert r['ever_observed_population_fraction']==1
    assert r['annual_peak_fraction']==.5
    assert sum(r['peak_population_partition'].values())==1
    assert r['peak_population_partition']['future_first_hot']==.5

def test_dynamic_weights_and_quantization_are_explicit():
    q=np.array([[30000,0],[13107,0]],dtype=np.uint16);r=summarize(q,np.array([[1.,9.],[9.,1.]]),np.array([0,12]))
    assert r['annual_peak_fraction']==.9 and not r['population_constant']
    assert r['threshold_sensitive_q13107_count']==1

def test_holdout_and_wrong_semantics_rejected():
    valid=dict(split='fit',grade='B',scored=True,threshold=20);validate_target(valid)
    for patch in [dict(split='holdout'),dict(grade='C'),dict(scored=False),dict(threshold='positive')]:
        with pytest.raises(ValueError):validate_target({**valid,**patch})


def test_hot_cold_hot_is_past_cold_at_peak_not_future_or_omitted():
    q=np.array([[30000,0,0],[0,30000,0],[30000,0,0]],dtype=np.uint16)
    weights=np.array([[1.,2.,1.]]*3);result=summarize(q,weights,np.array([0,12,24]))
    partition=result['peak_population_partition']
    assert partition==dict(current_hot=.5,previously_hot_now_cold=.25,future_first_hot=0.,never_observed_hot=.25)
