from .retained_history import historical_config, historical_operator_source
"""Merchant eligibility reader only: compatible RNG/dose and real source witnesses."""
from copy import deepcopy
import json,math,sys,types
from pathlib import Path
import numpy as np
import pytest
from .test_structural import tiny_world,SPEC
from .worlds import Timeline
from .structural import StructuralRun
ROOT=Path(__file__).resolve().parents[2]
PARENT='obsession_market_drive005_full_20261114'
READERS={'coffee':'market_x','tea':'shared_market','tobacco':'market_x'}

def world(readers=READERS, merchant_location_pulse=None):
    g,state=tiny_world();state['markets']['0']['merchants']={'A':1.,'B':1.};state['markets']['1']['merchants']={'A':1.,'B':1.}
    cfg=deepcopy(historical_config(PARENT));cfg['disabled_rules']=['ownership']
    if readers is not None:cfg['fixed']['contact_market_readers']=readers
    if merchant_location_pulse is not None:cfg['fixed']['merchant_location_pulse']=merchant_location_pulse
    run=StructuralRun(g,Timeline(g,[state],kind='R',faith_groups={'sunni':'muslim'}),cfg,SPEC,end_month=3)
    for m in (0,1):run.state.markets[m]['merchants']={0:1.,1:1.}
    for sim in run.sims.values():sim.origin_node=None;sim.origin_month=99999;sim.open_wave();sim.market_strength_month=sim.t
    return run

@pytest.mark.parametrize('good',['coffee','tea','tobacco'])
@pytest.mark.parametrize('xhot',[False,True])
def test_reader_conflict_forward_reverse_probability_dose_and_source_witness(good,xhot):
    run=world();s=run.sims[good];s.shared_market[:]=[0 if xhot else 20,0,0];s.market_x[:]=[20 if xhot else 0,0,0]
    class Always:
        def random(self):return 0.
    s.contact_rng=Always();run.prepare_good(s)
    expected=xhot if good!='tea' else not xhot
    rows=run.contact_signal_diagnostics
    assert bool(rows)==expected
    if expected:
        assert {r['reverse'] for r in rows}=={False,True}
        for row in rows:
            assert row['source_markets']==[0] and row['source_witness']==0 and row['target_market']==1
            assert row['source_signal']==[20.] and row['offered_amount']==28. and row['accepted']
            profile=run.config['profiles'][good];affinity=profile.get('affinity',1.)*profile.get('religion_group',{}).get('muslim',1.)*profile.get('culture',{}).get('test',1.)
            assert row['probability']==pytest.approx(-math.expm1(-run.config['params']['lambda_contact']*affinity/12))
        assert s.x[1]==56. # two original independent forward/reverse +28 attempts, no new cold gate.


def test_fixed_zone_style_source_is_preserved_only_for_tea():
    run=world()
    for good,s in run.sims.items():
        s.shared_market[:]=[100,0,0];s.market_x[:]=0
        class Always:
            def random(self):return 0.
        s.contact_rng=Always();run.prepare_good(s)
    assert {r['good'] for r in run.contact_signal_diagnostics}=={'tea'}


def test_new_reader_requires_dynamic_and_current_snapshot():
    run=world();s=run.sims['coffee'];s.market_strength_month=-1
    with pytest.raises(RuntimeError,match='snapshot'):run.prepare_good(s)
    from .test_market_count import make
    with pytest.raises(ValueError,match='dynamic'):make('count',fixed={'contact_market_readers':READERS})


@pytest.mark.parametrize('readers',[None,{'coffee':'shared_market','tea':'shared_market','tobacco':'shared_market'}])
def test_default_shared_prepare_exact_to_raw_D005_state_rng_and_inputs(monkeypatch,readers):
    source=historical_operator_source(PARENT,'structural.py')
    mod=types.ModuleType('tools.obsession_sim._contact_parent');mod.__package__='tools.obsession_sim';monkeypatch.setitem(sys.modules,mod.__name__,mod)
    exec(compile(source,'<D005 prepare>','exec'),mod.__dict__)
    def trace(prepare):
        r=world(readers);s=r.sims['tea'];s.shared_market[:]=[20,0,0];s.market_x[:]=0;rows=[]
        for month in range(1200):
            s.t=month;prepare(r,s);rows.append((s.x.copy(),s.U,s.length,s.head))
        return rows,s.contact_rng.getstate(),s.nonlocal_log,r.inputs_this_month
    a=trace(StructuralRun.prepare_good);b=trace(mod.StructuralRun.prepare_good)
    for x,y in zip(a[0],b[0]):np.testing.assert_array_equal(x[0],y[0]);assert x[1:]==y[1:]
    assert a[1:]==b[1:]


@pytest.mark.parametrize('return_months, excites', [({0},False), (set(range(8)),True), ({0,40,80,120,160,200,240,280},False)])
def test_merchant_location_pulse_uses_real_returns_and_retains_reaction(return_months, excites):
    run = world(merchant_location_pulse=1.3)
    sim = run.sims['tea']
    sim.shared_market[:] = [20.,0.,0.]
    sim.market_x[:] = [20.,0.,0.]
    threshold = run.config['fixed']['local_excitable_T']
    assert run.config['fixed']['contact_amount'] == 28.

    class ReturnOnlyAtSelectedMonths:
        def __init__(self):
            self.month = None
            self.calls = 0

        def random(self):
            if self.month != sim.t:
                self.month = sim.t
                self.calls = 0
            self.calls += 1
            return 0. if sim.t in return_months and self.calls == 1 else 1.

    sim.contact_rng = ReturnOnlyAtSelectedMonths()
    crossed = False
    first_heat = None
    for month in range(max(return_months)+12):
        sim.t = month
        sim.market_strength_month = month
        sim.snapshot_any_hot_senders()
        run.prepare_good(sim)
        z = sim.x[1]/100.
        crossed |= z > threshold and (1.-z)*(z-threshold) > sim.fatigue[1]
        sim.local_reaction()
        if first_heat is None:
            first_heat = sim.x[1]
    assert first_heat < 1.3
    assert sim.fatigue[1] > 0.
    assert crossed == excites
    assert len(run.contact_signal_diagnostics) == len(return_months)
    for row in run.contact_signal_diagnostics:
        assert row['offered_amount'] == 1.3 and row['accepted']
        assert row['target_location_x_after'] - row['target_location_x_before'] == pytest.approx(1.3)


@pytest.mark.parametrize('dose', [False,0.,6.,float('nan')])
def test_merchant_location_pulse_rejects_nonphysical_or_supercritical_amount(dose):
    with pytest.raises(ValueError, match='positive subcritical dose'):
        world(merchant_location_pulse=dose)
