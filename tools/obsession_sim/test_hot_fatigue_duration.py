"""Hot-only low-affinity duration contracts, with exact cold/default controls."""
from pathlib import Path
import json
import numpy as np
import pytest
from .test_fatigue_affinity import trajectory
from .test_remote_neighbor_contract import remote_case
ROOT=Path(__file__).resolve().parents[2]

def archived_v2_reaction():
    source=json.loads((ROOT/'tmp/obsession_coffee_any_hot_fix_full_20261113/source_bundle.json').read_text(encoding='utf-8'))['files']['tools/obsession_sim/local_excitable.py']['source']
    namespace={'__name__':'tools.obsession_sim._archived_v2_hot','__package__':'tools.obsession_sim'}
    exec(compile(source,'<actual v2 archived local reaction>','exec'),namespace)
    return namespace['LocalExcitableSimulation'].local_reaction

def test_default_multiplier_exact_to_actual_v2_archive():
    for good,group in [('coffee','christian'),('coffee','dharmic'),('coffee','muslim'),('tea','buddhist'),('tobacco','christian')]:
        np.testing.assert_array_equal(trajectory(group,True,good,months=1200),trajectory(group,True,good,months=1200,reaction=archived_v2_reaction()))

@pytest.mark.parametrize('group',['christian','dharmic'])
def test_cold_until_and_including_first_hot_month_is_bitwise_unchanged(group):
    before=trajectory(group,True,initial=0,monthly_input=.144,months=700)
    after=trajectory(group,True,initial=0,monthly_input=.144,months=700,hot_multiplier=.7)
    first=int(np.flatnonzero(before[:,0]>=20)[0]);assert int(np.flatnonzero(after[:,0]>=20)[0])==first
    np.testing.assert_array_equal(before[:first+1],after[:first+1])
    pulse_before=trajectory(group,True,months=1);pulse_after=trajectory(group,True,months=1,hot_multiplier=.7)
    np.testing.assert_array_equal(pulse_before,pulse_after)

@pytest.mark.parametrize('group',['christian','dharmic'])
def test_low_group_hot_phase_lasts_longer_without_recovery_or_residual(group):
    before=trajectory(group,True,months=1600);after=trajectory(group,True,months=1600,hot_multiplier=.7)
    assert np.count_nonzero(after[:,0]>=20)>np.count_nonzero(before[:,0]>=20)+100
    assert np.all(np.diff(after[:,1])>=0) and after[-1,0]==0

@pytest.mark.parametrize('good,group,B,policy',[('coffee','muslim',0.,1.),('coffee','muslim',.550538,.5),('tea','christian',0.,1.),('tobacco','muslim',0.,1.)])
def test_strong_religion_and_other_goods_remain_exact(good,group,B,policy):
    before=trajectory(group,True,good,barrier=B,policy=policy,months=1600,reaction=archived_v2_reaction())
    after=trajectory(group,True,good,barrier=B,policy=policy,months=1600,hot_multiplier=.7)
    np.testing.assert_array_equal(before,after)

@pytest.mark.parametrize('faith',['catholic','hindu'])
def test_single_remote_mutual_hot_pair_eventually_extinguishes(faith):
    result=remote_case(faith=faith,months=1400,pump_months=1,n=2,hot_multiplier=.7)
    assert result['effective_hot_multiplier']==.7
    assert len(result['trace'])==1400 and result['deliveries']==[(0,True)]
    assert result['first20'] is not None
    assert result['trace'][-1]['donor_x']==result['trace'][-1]['receiver_x']==0
    assert np.all(np.diff([row['receiver_f'] for row in result['trace']])>=0)

def test_candidate_single_ownership_wine_transmits_then_stops_after_cooling():
    result=remote_case('ownership',wine=True,months=1400,pump_months=1,n=2,hot_multiplier=.7)
    assert result['effective_hot_multiplier']==.7 and result['deliveries']==[(0,True)]
    assert result['first6'] is not None and result['first20'] is not None
    assert all(row['donor_x']>=20 for row in result['trace'][:result['first20']+1])
    assert all(row['adjacency']==0 for row in result['trace'] if not row['donor_snapshot'])
    assert result['trace'][-1]['donor_x']==result['trace'][-1]['receiver_x']==0
