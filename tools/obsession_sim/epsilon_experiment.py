"""Single epsilon-only heat-duration full run; fit-only monthly observation, no target edits."""
from pathlib import Path
from copy import deepcopy
from collections import deque
import argparse, base64, gzip, hashlib, json, shutil, sys, time
import numpy as np
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from .single_wave_fit import SingleWaveExperiment
from . import experiment as runtime
from .acceptance import RunMetrics
from .metrics import resolve_nodes
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'tmp/obsession_adjacency_p00375_full_20261112'
HYSTERESIS_PROTOCOL = 'preemption-hysteresis/1'
COUNTRY_CAP_PROTOCOL = 'country-incumbency-cap/1'
COUNTRY_CAP_PARENT = 'tmp/intercontinental_enclave_relay_full_20261122_run1'
COUNTRY_CAP_FIXED = {
    'preemption_mode': "country_incumbency_cap",
    'preemption_k_min': 0.3,
    'preemption_subthreshold_cap': 0.56,
    'preemption_active_sub_cap': 0.2,
    'capacity_fatigue_floor': 0.06,
    'market_stage3_fatigue_floor': 0.2,
    'incumbency_acquire_share': 0.2,
    'incumbency_stage3_acquire_share': 0.1,
    'incumbency_capital_acquire_x': 60,
    'incumbency_capital_min_share': 0.05,
    'incumbency_active_share': 0.18,
    'tea_pivot_min_months': 600,
    'tea_pivot_coffee_max_share': 0.35,
    'tea_pivot_tea_min_share': 0.35,
    'tea_pivot_coffee_retain': 0.45,
    'tea_pivot_tea_pulse': 8,
    'tea_pivot_multiplier': 1.25,
    'tea_pivot_duration': 60,
}
DOMESTIC_RELAY_PROTOCOL = 'domestic-market-relay/1'
DOMESTIC_RELAY_PARENT = 'tmp/preemption_hysteresis_full_20261120_run1'
DOMESTIC_RELAY_FIXED = {
    'ownership_mode': 'domestic_market_relay',
    'ownership_location_pulse': 1.3,
    'ownership_market_pulse': 0.25,
    'ownership_colonial_inbound_scale': 0.40,
    'ownership_enclave_outbound_scale': 0.15,
}
SOVEREIGN_CAPITAL_RELAY_PROTOCOL = 'sovereign-capital-relay/1'
SOVEREIGN_CAPITAL_RELAY_PARENT = 'tmp/preemption_hysteresis_full_20261120_run1'
SOVEREIGN_CAPITAL_RELAY_FIXED = {
    'ownership_mode': 'sovereign_capital_relay',
    'ownership_location_pulse': 1.3,
    'ownership_land_inbound_scale': 0.04,
    'ownership_colonial_inbound_scale': 0.25,
    'ownership_enclave_outbound_scale': 0.20,
    'ownership_enclave_market_pulse': 0.15,
}
INTERCONTINENTAL_ENCLAVE_RELAY_PROTOCOL = 'intercontinental-enclave-relay/1'
INTERCONTINENTAL_ENCLAVE_RELAY_PARENT = SOVEREIGN_CAPITAL_RELAY_PARENT
INTERCONTINENTAL_ENCLAVE_RELAY_FIXED = {
    'ownership_mode': 'intercontinental_enclave_relay',
    'ownership_location_pulse': 1.3,
    'ownership_land_inbound_scale': 0.04,
    'ownership_colonial_inbound_scale': 0.32,
    'ownership_enclave_outbound_scale': 0.20,
    'ownership_enclave_market_pulse': 0.15,
}

OWNERSHIP_RELAY_PROTOCOLS = {
    DOMESTIC_RELAY_PROTOCOL: (DOMESTIC_RELAY_PARENT, DOMESTIC_RELAY_FIXED),
    SOVEREIGN_CAPITAL_RELAY_PROTOCOL: (SOVEREIGN_CAPITAL_RELAY_PARENT, SOVEREIGN_CAPITAL_RELAY_FIXED),
    INTERCONTINENTAL_ENCLAVE_RELAY_PROTOCOL: (
        INTERCONTINENTAL_ENCLAVE_RELAY_PARENT, INTERCONTINENTAL_ENCLAVE_RELAY_FIXED),
}
HYSTERESIS_FIXED = {
    'preemption_mode': 'capacity_hysteresis',
    'preemption_k_min': 0.30,
    'preemption_b_mid': 0.25,
    'preemption_power': 5.0,
    'preemption_subthreshold_cap': 0.56,
    'preemption_active_sub_cap': 0.20,
    'incumbency_acquire_threshold': 20.0,
    'incumbency_release_threshold': 18.0,
    'incumbency_active_floor': 42.0,
    'habit_stage3_threshold': 45.0,
    'habit_fatigue_min': 0.02,
    'habit_fatigue_ref': 0.06,
    'capacity_fatigue_floor': 0.06,
    'market_stage3_fatigue_floor': 0.20,
}

def read(p): return json.loads(p.read_text(encoding="utf-8"))
def _json_scalar(value):
    if isinstance(value, np.generic): return value.item()
    if isinstance(value, np.ndarray): return value.tolist()
    raise TypeError(f'Unsupported observer JSON value: {type(value).__name__}')

def write(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2,default=_json_scalar)+"\n",encoding="utf-8")

def scope_sample(values,population):
    hot=np.asarray(values)>=20;weights=np.asarray(population);attained=float(weights[hot].sum());total=float(weights.sum())
    return hot,attained,total,bool(total>0 and attained>=.5*total)


def registered_candidate(baseline, protocol_path):
    protocol=read(protocol_path)
    path=ROOT/protocol['config_file'];raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=protocol['config_sha256']:raise ValueError('Candidate config hash mismatch')
    cfg=read(path);restored=deepcopy(cfg)
    if protocol['version'] == COUNTRY_CAP_PROTOCOL:
        expected = deepcopy(baseline)
        before = baseline['fixed']
        expected['fixed'].update(COUNTRY_CAP_FIXED)
        delta = {f'fixed.{key}': [before.get(key), value] for key, value in COUNTRY_CAP_FIXED.items()
                 if before.get(key) != value}
        if (cfg != expected or protocol['change'] != delta
                or protocol['parent_run'] != COUNTRY_CAP_PARENT
                or protocol['comparison_run'] != COUNTRY_CAP_PARENT
                or protocol['execution'] != 'full6000'
                or before['ownership_mode'] != 'intercontinental_enclave_relay'
                or before['preemption_mode'] != 'capacity_hysteresis' or baseline['disabled_rules']):
            raise ValueError('Plan C must match its registered B2.1 preemption delta')
        parent_run = ROOT / COUNTRY_CAP_PARENT
        for name, digest in protocol['parent_files'].items():
            if hashlib.sha256((parent_run / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f'Plan C parent file changed: {name}')
        parent = read(parent_run / 'run_started.json')
        completed = read(parent_run / 'completed.json')
        if (parent['config'] != baseline or completed['manifest'] != parent
                or parent['months'] != 6000 or completed['months'] != 6000 or not completed['service_complete']
                or protocol['source_runtime_hash'] != parent['runtime_hash']
                or any(protocol[field] != parent[field] for field in
                       ('world_hash', 'graph_hash', 'profile_sha256', 'saved_world_inputs'))):
            raise ValueError('Plan C requires the completed registered B2.1 scientific inputs')
        return cfg, protocol
    if protocol.get('version') in ('merchant-market-wake-off/1', 'merchant-market-gain-down/1', 'market-heat-level/1', 'market-heat-rise/1', 'merchant-market-accumulation/1', 'merchant-market-retention/1', 'merchant-location-accumulation/1', 'market-low-heat-fatigue/1', 'regional-merchant-network/1', 'capacity-ceiling-preemption/1', HYSTERESIS_PROTOCOL, *OWNERSHIP_RELAY_PROTOCOLS):
        accumulation = protocol['version']=='merchant-market-accumulation/1'
        heat_rise = protocol['version']=='market-heat-rise/1'
        heat_level = protocol['version']=='market-heat-level/1'
        gain_down = protocol['version'] == 'merchant-market-gain-down/1'
        retention = protocol['version']=='merchant-market-retention/1'
        location_accumulation = protocol['version']=='merchant-location-accumulation/1'
        low_heat_fatigue = protocol['version']=='market-low-heat-fatigue/1'
        regional_network = protocol['version']=='regional-merchant-network/1'
        capacity_preemption = protocol['version']=='capacity-ceiling-preemption/1'
        hysteresis = protocol['version'] == HYSTERESIS_PROTOCOL
        ownership_relay = protocol['version'] in OWNERSHIP_RELAY_PROTOCOLS
        if ownership_relay:
            relay_parent, relay_fixed = OWNERSHIP_RELAY_PROTOCOLS[protocol['version']]
            if (protocol['parent_run'] != relay_parent
                    or protocol['comparison_run'] != relay_parent
                    or protocol.get('execution') != 'full6000'
                    or baseline['disabled_rules'] != ['ownership']
                    or cfg['disabled_rules'] != []
                    or baseline['fixed'].get('preemption_mode') != 'capacity_hysteresis'
                    or any(key in baseline['fixed'] for key in relay_fixed)):
                raise ValueError('Ownership relay requires the registered preemption-hysteresis parent')
            expected_change = {'disabled_rules': [['ownership'], []]}
            expected_change.update({f'fixed.{key}': [None, value] for key, value in relay_fixed.items()})
            if protocol.get('change') != expected_change:
                raise ValueError('Ownership relay must match its registered ownership delta')
            for key, value in relay_fixed.items():
                if restored['fixed'].pop(key, None) != value:
                    raise ValueError(f'Ownership relay field mismatch: {key}')
            restored['disabled_rules'] = ['ownership']
        elif hysteresis:
            fixed = baseline['fixed']
            if fixed.get('preemption_mode') != 'capacity_ceiling' or protocol['comparison_run'] != protocol['parent_run']:
                raise ValueError('Preemption hysteresis requires its completed capacity-ceiling comparison parent')
            expected_change = {
                f'fixed.{key}': [fixed.get(key), value]
                for key, value in HYSTERESIS_FIXED.items() if fixed.get(key) != value
            }
            if protocol.get('change') != expected_change:
                raise ValueError('Preemption hysteresis must match the registered competition delta')
            for key, value in HYSTERESIS_FIXED.items():
                if restored['fixed'].get(key) != value:
                    raise ValueError(f'Preemption hysteresis field mismatch: {key}')
                if key in fixed:
                    restored['fixed'][key] = fixed[key]
                else:
                    restored['fixed'].pop(key)
        elif capacity_preemption:
            fixed = baseline['fixed']
            if (not fixed.get('regional_merchant_archive')
                    or not fixed.get('regional_merchant_archive_sha256')
                    or fixed.get('market_low_heat_fatigue_floor') != .25
                    or fixed.get('merchant_location_pulse') != 1.3
                    or fixed.get('market_natural_cooling_scale') != .2
                    or fixed.get('merchant_market_pulse') != .25
                    or fixed.get('merchant_market_live_source') is not True
                    or fixed.get('merchant_market_wake') is not False):
                raise ValueError('Capacity-ceiling preemption requires the completed regional merchant network parent')
            new_fields = {
                'preemption_mode': 'capacity_ceiling',
                'preemption_k_min': 0.30,
                'preemption_b_mid': 0.25,
                'preemption_power': 5.0,
                'preemption_subthreshold_cap': 0.56,
                'habit_fatigue_ref': 0.05,
                'capacity_fatigue_floor': 0.06,
                'market_stage3_fatigue_floor': 0.20,
            }
            if any(k in fixed for k in new_fields):
                raise ValueError('Parent baseline must not already define capacity-ceiling preemption fields')
            expected_change = {f'fixed.{k}': [None, v] for k, v in new_fields.items()}
            if protocol.get('change') != expected_change:
                raise ValueError('Capacity-ceiling preemption must match registered fixed parameter delta')
            for k, expected_val in new_fields.items():
                if restored['fixed'].pop(k, None) != expected_val:
                    raise ValueError(f'Capacity-ceiling preemption field mismatch: {k}')
        elif regional_network:
            fixed = baseline['fixed']
            archive_rel = restored['fixed'].get('regional_merchant_archive')
            archive_sha = restored['fixed'].get('regional_merchant_archive_sha256')
            if ('regional_merchant_archive' in fixed or 'regional_merchant_archive_sha256' in fixed
                    or fixed.get('merchant_location_pulse') != 1.3
                    or fixed.get('market_natural_cooling_scale') != .2
                    or fixed.get('merchant_market_pulse') != .25
                    or fixed.get('merchant_market_live_source') is not True
                    or fixed.get('market_low_heat_fatigue_floor') != .25
                    or fixed.get('merchant_market_wake') is not False):
                raise ValueError('Regional merchant network requires the completed market low-heat fatigue parent')
            expected_change = {
                'fixed.regional_merchant_archive': [None, archive_rel],
                'fixed.regional_merchant_archive_sha256': [None, archive_sha],
            }
            if (not isinstance(archive_rel, str) or not archive_rel
                    or not isinstance(archive_sha, str) or not archive_sha
                    or not (ROOT / archive_rel).is_file()
                    or hashlib.sha256((ROOT / archive_rel).read_bytes()).hexdigest() != archive_sha
                    or protocol.get('change') != expected_change):
                raise ValueError('Regional merchant network must bind only a valid verified regional merchant archive')
        elif low_heat_fatigue:
            field = 'market_low_heat_fatigue_floor'
            floor = restored['fixed'].get(field)
            fixed = baseline['fixed']
            if (field in fixed or fixed.get('merchant_location_pulse') != 1.3
                    or fixed.get('market_natural_cooling_scale') != .2
                    or fixed.get('merchant_market_pulse') != .25
                    or fixed.get('merchant_market_live_source') is not True):
                raise ValueError('Low-heat fatigue requires the completed merchant location accumulation parent')
            if (type(floor) not in (int,float) or not 0 < floor < 1.
                    or protocol.get('change') != {'fixed.' + field: [None, floor]}):
                raise ValueError('Low-heat fatigue may change only its positive subunit fatigue floor')
        elif location_accumulation:
            field = 'merchant_location_pulse'
            dose = restored['fixed'].get(field)
            fixed = baseline['fixed']
            if (field in fixed or fixed.get('contact_amount') != 28.
                    or fixed.get('market_natural_cooling_scale') != .2
                    or fixed.get('merchant_market_pulse') != .25
                    or fixed.get('merchant_market_live_source') is not True):
                raise ValueError('Merchant location accumulation requires the completed .2 market retention parent')
            if (type(dose) not in (int, float)
                    or not 0 < dose < min(100*fixed['local_excitable_T'], fixed['theta'])
                    or protocol.get('change') != {'fixed.' + field: [None, dose]}):
                raise ValueError('Location accumulation requires only a subcritical merchant location pulse')
        elif retention:
            field = 'market_natural_cooling_scale'
            old_scale = baseline['fixed'].get(field)
            new_scale = restored['fixed'].get(field)
            if (old_scale != .5 or baseline['fixed'].get('merchant_market_pulse') != .25
                    or baseline['fixed'].get('merchant_market_live_source') is not True
                    or baseline['fixed'].get('market_internal_mode') != 'dynamic'):
                raise ValueError('Retention requires the completed .25 merchant-accumulation parent')
            if (type(new_scale) not in (int, float) or not 0 < new_scale < old_scale
                    or protocol.get('change') != {'fixed.' + field: [old_scale, new_scale]}):
                raise ValueError('Only a lower, positive natural market cooling scale may change')
        elif accumulation:
            dose = restored['fixed'].get('merchant_market_pulse')
            change = {
                'fixed.merchant_market_pulse': [28., dose],
                'fixed.merchant_market_live_source': [None, True],
                'fixed.market_heat_rise_per_month': [.4, None],
            }
            if protocol.get('change') != change or not 0 < dose < min(100*baseline['fixed']['local_excitable_T'], baseline['fixed']['theta']):
                raise ValueError('Invalid subcritical merchant receipt experiment')
        elif heat_rise:
            if protocol.get('change')!={'fixed.market_time_scale':[.5,.25],'fixed.market_heat_level_rate':[.6,1.2],'fixed.market_heat_rise_per_month':[None,.4]}:raise ValueError('Only registered compensated market clock and heat-rise limit may change')
        elif heat_level:
            if protocol.get('change')!={'fixed.market_positive_output':[None,'heat_level'],'fixed.market_heat_level_rate':[None,.6]}:raise ValueError('Only registered sustained heat-level mode/rate may change')
        elif gain_down:
            change = protocol.get('change', {})
            if set(change) != {'fixed.merchant_market_receipt_gain'}:raise ValueError('Only merchant receipt gain may change')
            gain_before, gain_after = change['fixed.merchant_market_receipt_gain']
            if not (0 < gain_after < gain_before <= 1):raise ValueError('Merchant gain must decrease strictly within (0,1]')
        elif protocol.get('change') != {'fixed.merchant_market_wake': [True, False]}:raise ValueError('Only the registered merchant wake switch may change')
        parent_run = ROOT / protocol['parent_run']
        for name, digest in protocol['parent_files'].items():
            if hashlib.sha256((parent_run / name).read_bytes()).hexdigest() != digest:raise ValueError('Wake-off parent file changed: ' + name)
        parent = read(parent_run / 'run_started.json')
        if baseline != parent['config'] or parent['runtime_hash'] != protocol['source_runtime_hash']:raise ValueError('Wake-off parent configuration/runtime differs')
        expected_parent_world = protocol['source_world_hash'] if regional_network else protocol['world_hash']
        if parent['world_hash'] != expected_parent_world or any(parent[key] != protocol[key] for key in ('graph_hash', 'profile_sha256')):raise ValueError('Wake-off scientific input identity differs')
        saved = read(parent_run / 'inputs/registered_world/manifest.json')
        if saved != parent.get('saved_world_inputs') or saved != protocol['saved_world_inputs']:raise ValueError('Wake-off saved-world binding differs')
        for name, digest in saved.items():
            if hashlib.sha256((parent_run / 'inputs/registered_world' / name).read_bytes()).hexdigest() != digest:raise ValueError('Wake-off saved-world input changed: ' + name)
        if ownership_relay:
            completed = read(parent_run / 'completed.json')
            parent_protocol = ROOT/'docs/design/obsession/experiments/preemption_hysteresis_20261120/protocol.json'
            if (completed['months'] != 6000 or completed['service_complete'] is not True
                    or completed['manifest'] != parent or parent['months'] != 6000
                    or parent['candidate_protocol_sha256'] != hashlib.sha256(parent_protocol.read_bytes()).hexdigest()
                    or read(parent_protocol)['version'] != HYSTERESIS_PROTOCOL):
                raise ValueError('Ownership relay parent did not complete the registered 6000-month service')
        elif hysteresis or capacity_preemption:
            completed = read(parent_run / 'completed.json')
            if completed['months'] != 6000 or not completed['service_complete']:
                raise ValueError('Capacity-ceiling preemption parent did not complete service over 6000 months')
        elif regional_network:
            completed = read(parent_run / 'completed.json')
            if completed['months'] != 6000 or not completed['service_complete']:
                raise ValueError('Regional merchant network parent did not complete service over 6000 months')
            restored['fixed'].pop('regional_merchant_archive')
            restored['fixed'].pop('regional_merchant_archive_sha256')
        elif low_heat_fatigue:
            completed = read(parent_run / 'completed.json')
            if completed['months'] != 6000 or not completed['service_complete']:
                raise ValueError('Low-heat fatigue parent did not complete service over 6000 months')
            restored['fixed'].pop(field)
        elif location_accumulation:
            completed = read(parent_run / 'completed.json')
            if completed['months'] != 6000 or not completed['service_complete']:
                raise ValueError('Merchant location accumulation parent did not complete service over 6000 months')
            restored['fixed'].pop(field)
        elif retention:
            if read(parent_run / 'completed.json')['months'] != 6000:
                raise ValueError('Retention parent did not complete 6000 months')
            restored['fixed'][field] = old_scale
        elif accumulation:
            if restored['fixed'].pop('merchant_market_live_source', None) is not True or 'market_heat_rise_per_month' in restored['fixed']:
                raise ValueError('Accumulation requires live native sourcing and uncapped native response')
            if baseline['fixed'].get('merchant_market_pulse') != 28. or baseline['fixed'].get('market_heat_rise_per_month') != .4 or 'merchant_market_live_source' in baseline['fixed']:
                raise ValueError('Accumulation must branch from the previous completed heat-rise experiment')
            restored['fixed']['merchant_market_pulse'] = 28.
            restored['fixed']['market_heat_rise_per_month'] = .4
        elif heat_rise:
            if baseline['fixed'].get('market_positive_output')!='heat_level' or baseline['fixed'].get('market_time_scale')!=.5 or baseline['fixed'].get('market_heat_level_rate')!=.6 or 'market_heat_rise_per_month' in baseline['fixed']:raise ValueError('Heat-rise parent must be actual instantaneous heat-level .6')
            if restored['fixed'].pop('market_heat_rise_per_month',None)!=.4 or restored['fixed'].get('market_time_scale')!=.25 or restored['fixed'].get('market_heat_level_rate')!=1.2:raise ValueError('Wrong selected coordinated response parameters')
            restored['fixed']['market_time_scale']=.5;restored['fixed']['market_heat_level_rate']=.6
        elif heat_level:
            if restored['fixed'].pop('market_positive_output',None)!='heat_level' or restored['fixed'].pop('market_heat_level_rate',None)!=.6:raise ValueError('Invalid heat-level candidate')
            if any(k in baseline['fixed'] for k in ('market_positive_output','market_heat_level_rate')):raise ValueError('Heat-level parent must retain legacy positive output')
            if baseline['fixed']['merchant_market_receipt_gain']!=.008 or baseline['fixed']['merchant_market_wake'] is not False:raise ValueError('Heat-level requires actual .008 wake-off parent')
        elif gain_down:
            if restored['fixed'].get('merchant_market_wake') is not False or baseline['fixed'].get('merchant_market_wake') is not False:raise ValueError('Gain-down retains wake off')
            if baseline['fixed'].get('merchant_market_receipt_gain') != gain_before or restored['fixed'].get('merchant_market_receipt_gain') != gain_after:raise ValueError('Gain-down registered doses differ')
            restored['fixed']['merchant_market_receipt_gain'] = gain_before
        else:
            if restored['fixed'].get('merchant_market_wake') is not False or baseline['fixed'].get('merchant_market_wake') is not True:raise ValueError('Wake-off requires true to false')
            restored['fixed']['merchant_market_wake'] = True
        if restored != baseline:raise ValueError('Merchant candidate must change only its registered field')
        return cfg, protocol
    if protocol.get('version') in ('market-tradition-J018-full/1','atlantic-merchant-world/1'):
        from .tradition_full import candidate
        _,verified=candidate(protocol)
        return verified,protocol
    if protocol.get('version') in ('market-hot-count/1','market-dynamic-state/1','market-phase-output/1','market-bounded-phase/1','market-late-phase/1','market-drive005/1','market-half-contact/1','market-threshold003/1','market-natural-cooling/1','spread-slowdown080/1','market-tradition-J018-full/1','atlantic-merchant-world/1'):
        from .market_count_probe import candidate
        _, verified = candidate(protocol)
        if protocol.get('execution') != 'full6000': raise ValueError('Use the separately registered full market-count protocol')
        return verified, protocol
    if protocol.get('version')=='coffee-hot-fatigue-duration/1':
        if protocol.get('change')!={'fixed.coffee_hot_fatigue_multiplier':[1.,.7]}:raise ValueError('Only registeredH.7 hot duration trial permitted')
        comparison_path=ROOT/protocol['comparison_config_file']
        if hashlib.sha256(comparison_path.read_bytes()).hexdigest()!=protocol['comparison_config_sha256']:raise ValueError('Comparison config hash mismatch')
        comparison=read(comparison_path)
        if restored['fixed'].pop('coffee_hot_fatigue_multiplier',None)!=.7 or restored!=comparison:raise ValueError('Only hot fatigue multiplier may differ from v2')
        if not restored['fixed'].pop('coffee_any_hot_adjacency') or restored['fixed'].pop('coffee_any_hot_J')!=.18 or not restored['fixed'].pop('coffee_fatigue_affinity_normalization'):raise ValueError('Requires latest v2 coupling and local model')
        restored['params']['p']=baseline['params']['p']
        if comparison['params']['p']!=.003 or restored!=baseline:raise ValueError('Invalid hot-phase parent')
    elif protocol.get('version')=='coffee-any-hot-exposure-fix/2':
        if protocol.get('change')!={'model.any_hot_exposure':['affinity_policy_divided_by_competition','affinity_policy_only']}:raise ValueError('Unknown exposure correction')
        comparison_path=ROOT/protocol['comparison_config_file']
        if hashlib.sha256(comparison_path.read_bytes()).hexdigest()!=protocol['comparison_config_sha256']:raise ValueError('Comparison config hash mismatch')
        comparison=read(comparison_path)
        if cfg!=comparison or not cfg['fixed'].get('coffee_any_hot_adjacency') or cfg['fixed']['coffee_any_hot_J']!=.18:raise ValueError('Exposure correction must preserve configuration')
        restored['fixed'].pop('coffee_any_hot_adjacency');restored['fixed'].pop('coffee_any_hot_J')
        if restored['fixed'].pop('coffee_fatigue_affinity_normalization',None) is not True:raise ValueError('Requires latest normalized local model')
        restored['params']['p']=baseline['params']['p']
        if comparison['params']['p']!=.003 or restored!=baseline:raise ValueError('Invalid corrected-model parent')
    elif protocol.get('version')=='coffee-any-hot-pull/1':
        if protocol.get('change')!={'fixed.coffee_any_hot_adjacency':[False,True],'fixed.coffee_any_hot_J':[None,.18]}:raise ValueError('Only registered any-hot J=.18 is permitted')
        comparison_path=ROOT/protocol['comparison_config_file']
        if hashlib.sha256(comparison_path.read_bytes()).hexdigest()!=protocol['comparison_config_sha256']:raise ValueError('Comparison config hash mismatch')
        comparison=read(comparison_path)
        if restored['fixed'].pop('coffee_any_hot_adjacency',None) is not True or restored['fixed'].pop('coffee_any_hot_J',None)!=.18 or restored!=comparison:raise ValueError('Only registered any-hot fields may differ')
        if restored['fixed'].pop('coffee_fatigue_affinity_normalization',None) is not True:raise ValueError('Requires latest fatigue normalization')
        restored['params']['p']=baseline['params']['p']
        if comparison['params']['p']!=.003 or restored!=baseline:raise ValueError('Invalid parent configuration')
    elif protocol.get('version')=='coffee-fatigue-affinity-normalization/1':
        if protocol.get('change')!={'fixed.coffee_fatigue_affinity_normalization':[False,True]}:raise ValueError('Only registered coffee fatigue switch is allowed')
        comparison_path=ROOT/protocol['comparison_config_file']
        if hashlib.sha256(comparison_path.read_bytes()).hexdigest()!=protocol['comparison_config_sha256']:raise ValueError('Comparison config hash mismatch')
        comparison=read(comparison_path)
        if restored['fixed'].pop('coffee_fatigue_affinity_normalization',None) is not True or restored!=comparison:raise ValueError('Only the fatigue switch may differ from p003')
        restored['params']['p']=baseline['params']['p']
        if comparison['params']['p']!=.003 or restored!=baseline:raise ValueError('Comparison must be the registered p003 baseline')
    else:
        if protocol.get('version')!='p003-single-parameter-slowdown/1' or protocol.get('change')!={'params.p':[.00375,.003]}:raise ValueError('Unknown registered candidate')
        restored['params']['p']=baseline['params']['p']
        if baseline['params']['p']!=.00375 or cfg['params']['p']!=.003 or restored!=baseline:raise ValueError('Candidate must change only p from .00375 to .003')
    return cfg,protocol

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--months',type=int,default=6000);parser.add_argument('--current',action='store_true');parser.add_argument('--epsilon',type=float,default=.00175);parser.add_argument('--out',default='tmp/obsession_epsilon00175_full_20261112');parser.add_argument('--unmasked-playback',action='store_true',help='Export all three goods without holdout display masking; scoring remains fit-only');parser.add_argument('--candidate-protocol',help='Explicit registered candidate; requires --current --unmasked-playback and6000 months');parser.add_argument('--integration-check',action='store_true',help='Explicit 1..24-month candidate export fixture; never a full experiment');parser.add_argument('--reproduce-run',help='Independently reproduce an archived run from its own saved config/graph/R inputs, always full visibility');parser.add_argument('--merchant-protocol',help='Explicit bound merchant-to-market experiment; source ownership-off retained');parser.add_argument('--time-scale-protocol',help='Explicit new-runtime tenfold endogenous-clock experiment bound to retained J1517');parser.add_argument('--diagnostic-protocol',help='Explicit single ownership-off diagnosis bound to retained J1517; never promotes current')
    parser.add_argument('--config', help='Registered Plan C config with its sibling protocol.json')
    args=parser.parse_args()
    if args.config:
        if any((args.current, args.candidate_protocol, args.reproduce_run, args.merchant_protocol,
                args.time_scale_protocol, args.diagnostic_protocol)):
            parser.error('--config selects its own registered candidate and archived parent')
        protocol_path = (ROOT / args.config).resolve().with_name('protocol.json')
        config_protocol = read(protocol_path)
        if (config_protocol['version'] != COUNTRY_CAP_PROTOCOL
                or (ROOT / config_protocol['config_file']).resolve() != (ROOT / args.config).resolve()):
            parser.error('--config requires the config bound by the sibling Plan C protocol')
        args.current = True
        args.candidate_protocol = protocol_path.relative_to(ROOT).as_posix()
    if args.merchant_protocol and (not args.reproduce_run or args.current or args.candidate_protocol or args.diagnostic_protocol or args.time_scale_protocol or not 1<=args.months<=6000):raise ValueError('Merchant experiment requires only its explicit reproduced source and1..6000 months')
    if args.merchant_protocol:args.unmasked_playback=True
    if args.reproduce_run and (args.current or args.candidate_protocol):raise ValueError('Use --reproduce-run separately from baseline/candidate selection')
    if args.time_scale_protocol and (not args.reproduce_run or args.current or args.candidate_protocol or args.diagnostic_protocol or not 1<=args.months<=6000):raise ValueError('Time-scale experiment requires its explicit reproduced source, no other candidate, and1..6000 months')
    if args.time_scale_protocol:args.unmasked_playback=True
    if args.diagnostic_protocol and (not (args.current or args.reproduce_run) or args.candidate_protocol or not 1<=args.months<=6000):raise ValueError('Diagnosis requires current/reproduce-run, no candidate, and1..6000 months')
    if args.diagnostic_protocol:args.unmasked_playback=True
    if args.reproduce_run:args.unmasked_playback=True
    if args.integration_check and (not args.candidate_protocol or not 1<=args.months<=24):raise ValueError('Integration check requires explicit candidate and1..24 months')
    if args.candidate_protocol and (not args.current or not args.unmasked_playback or (args.months!=6000 and not args.integration_check)):raise ValueError('Registered candidate requires current inputs, full visibility and6000 months')
    if not args.current and args.epsilon != .00175:raise ValueError('Only registered epsilon .00175 is allowed')
    if args.current and not args.candidate_protocol and read(ROOT/'docs/design/obsession/experiments/current_working_baseline.json').get('pending_full_protocol'):
        raise ValueError('New world is registered but has no completed run yet; use the explicit pending_full_protocol entry in current_working_baseline.json, not an old-world reproduction')
    if args.current and not args.candidate_protocol and read(ROOT/'docs/design/obsession/experiments/current_working_baseline.json').get('mechanics_protocol'):
        raise ValueError('Current work uses new market-tradition mechanics, not a historical replay. Use: -m tools.obsession_sim.market_tradition_mechanics --months 2 --out <fresh directory>; published spread080 remains historical.')
    if args.candidate_protocol:
        requested=read(ROOT/args.candidate_protocol)
        if not (ROOT/requested.get('parent_run','')).exists():raise ValueError('Historical full protocol parent data retired; use --current or --reproduce-run for the retained current run. Original protocol/science hashes remain archived.')
    out=ROOT/args.out
    if (out/'run_started.json').exists(): raise RuntimeError('Never overwrite a prior run')
    out.mkdir(parents=True,exist_ok=True)
    if args.reproduce_run:
        source_run=ROOT/args.reproduce_run;parent_path=source_run/'run_started.json';parent=read(parent_path);cfg=deepcopy(parent['config'])
        graph_source=source_run/'inputs/graph/eu5_1337.json'
        if not graph_source.is_file():raise ValueError('The reproduced run must own inputs/graph/eu5_1337.json; see the handoff dependency manifest')
        graph_target=out/'inputs/graph/eu5_1337.json';graph_target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(graph_source,graph_target)
        exp=SingleWaveExperiment(out,graph_path=graph_target,base_snapshot_path=source_run/'inputs/R_base.json')
        if exp.runtime_hash!=parent['runtime_hash'] and not args.time_scale_protocol and not args.merchant_protocol:raise ValueError('Archived physical runtime differs; restore its source bundle rather than silently changing the reproduction')
        bindings=source_run/'inputs/world_bindings'
        if bindings.exists():
            target=out/'inputs/world_bindings';target.mkdir(parents=True,exist_ok=True)
            for file in bindings.glob('*.json'):(target/file.name).write_bytes(file.read_bytes())
    elif args.current:
        selected_protocol=read(ROOT/args.candidate_protocol) if args.candidate_protocol else {}
        metadata=({'run': selected_protocol['parent_run']} if selected_protocol.get('version') in ('market-hot-count/1','market-dynamic-state/1','market-phase-output/1','market-bounded-phase/1','market-late-phase/1','market-drive005/1','market-half-contact/1','market-threshold003/1','market-natural-cooling/1','spread-slowdown080/1','market-tradition-J018-full/1','atlantic-merchant-world/1','merchant-market-wake-off/1','merchant-market-gain-down/1','market-heat-level/1', 'market-heat-rise/1', 'merchant-market-accumulation/1', 'merchant-market-retention/1', 'merchant-location-accumulation/1', 'market-low-heat-fatigue/1', 'regional-merchant-network/1', 'capacity-ceiling-preemption/1', HYSTERESIS_PROTOCOL, COUNTRY_CAP_PROTOCOL, *OWNERSHIP_RELAY_PROTOCOLS)
                  else read(ROOT/'docs/design/obsession/experiments/current_working_baseline.json'))
        source_run=ROOT/metadata['run'];parent_path=source_run/'run_started.json';parent=read(parent_path)
        if not args.candidate_protocol and runtime.code_hash()!=parent['runtime_hash']:raise ValueError('Current scientific runtime differs from workspace. Use the explicit archived_reference_runner --reference ref2 entry; never label a new kernel as current reproduction.')
        cfg=(deepcopy(parent['config']) if selected_protocol.get('version') in ('market-hot-count/1','market-dynamic-state/1','market-phase-output/1','market-bounded-phase/1','market-late-phase/1','market-drive005/1','market-half-contact/1','market-threshold003/1','market-natural-cooling/1','spread-slowdown080/1','market-tradition-J018-full/1','atlantic-merchant-world/1','merchant-market-wake-off/1','merchant-market-gain-down/1','market-heat-level/1', 'market-heat-rise/1', 'merchant-market-accumulation/1', 'merchant-market-retention/1', 'merchant-location-accumulation/1', 'market-low-heat-fatigue/1', 'regional-merchant-network/1', 'capacity-ceiling-preemption/1', HYSTERESIS_PROTOCOL, COUNTRY_CAP_PROTOCOL, *OWNERSHIP_RELAY_PROTOCOLS) else read(ROOT/'docs/design/obsession/experiments/current_working_config.json'));assert cfg==parent['config']
        graph_source=source_run/'inputs/graph/eu5_1337.json'
        graph_target=out/'inputs/graph/eu5_1337.json';graph_target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(graph_source,graph_target)
        exp=SingleWaveExperiment(out,graph_path=graph_target,base_snapshot_path=source_run/'inputs/R_base.json')
        bindings=source_run/'inputs/world_bindings'
        if bindings.exists():
            target=out/'inputs/world_bindings';target.mkdir(parents=True,exist_ok=True)
            for file in bindings.glob('*.json'):(target/file.name).write_bytes(file.read_bytes())
    else:
        source_run=BASE
        parent_path=BASE/'run_started.json'
        if not parent_path.exists():raise ValueError('Historical comparison data retired; use --current --out <new directory>')
        parent=read(parent_path);exp=SingleWaveExperiment(out)
        cfg=deepcopy(parent['config']);cfg['fixed']['local_excitable_eps']=args.epsilon
        reverted=deepcopy(cfg);reverted['fixed']['local_excitable_eps']=.002;assert reverted==parent['config']
    protocol=None
    if args.candidate_protocol:cfg,protocol=registered_candidate(cfg,ROOT/args.candidate_protocol)
    if protocol and protocol['version'] in ('merchant-market-wake-off/1','merchant-market-gain-down/1','market-heat-level/1', 'market-heat-rise/1', 'merchant-market-accumulation/1', 'merchant-market-retention/1', 'merchant-location-accumulation/1', 'market-low-heat-fatigue/1', 'regional-merchant-network/1', 'capacity-ceiling-preemption/1', HYSTERESIS_PROTOCOL, COUNTRY_CAP_PROTOCOL, *OWNERSHIP_RELAY_PROTOCOLS):
        if source_run != ROOT/protocol['parent_run'] or exp.runtime_hash != protocol['runtime_hash']:raise ValueError('Wake-off selected parent/runtime differs')
    if protocol and protocol['version'] in ('coffee-fatigue-affinity-normalization/1','coffee-any-hot-pull/1','coffee-any-hot-exposure-fix/2','coffee-hot-fatigue-duration/1','market-hot-count/1','market-dynamic-state/1','market-phase-output/1','market-bounded-phase/1','market-late-phase/1','market-drive005/1','market-half-contact/1','market-threshold003/1','market-natural-cooling/1','spread-slowdown080/1','market-tradition-J018-full/1','atlantic-merchant-world/1'):
        parent_path=ROOT/protocol['comparison_run']/'run_started.json';parent=read(parent_path)
    if protocol and (protocol['version'].startswith('coffee-any-hot') or protocol['version'] in ('coffee-hot-fatigue-duration/1','market-hot-count/1','market-dynamic-state/1','market-phase-output/1','market-bounded-phase/1','market-late-phase/1','market-drive005/1','market-half-contact/1','market-threshold003/1','market-natural-cooling/1','spread-slowdown080/1','market-tradition-J018-full/1','atlantic-merchant-world/1')) and exp.runtime_hash!=protocol['runtime_hash']:
        raise ValueError('Registered any-hot runtime differs; use its archived source bundle or a newly registered v2 protocol, never silently replay v1 with corrected rules')
    diagnosis=None
    if args.diagnostic_protocol:
        diagnosis=read(ROOT/args.diagnostic_protocol)
        if diagnosis.get('version') not in ('ownership-off-J1517/1','reference2-ownership-off/1') or diagnosis.get('change')!={'disabled_rules':[[],['ownership']]}:raise ValueError('Only explicitly registered ownership diagnosis allowed')
        if source_run!=ROOT/diagnosis['source_run']:raise ValueError('Wrong diagnosis source')
        for name,digest in diagnosis['source_files'].items():
            if hashlib.sha256((source_run/name).read_bytes()).hexdigest()!=digest:raise ValueError('Diagnosis source differs: '+name)
        if any(parent[k]!=diagnosis[k] for k in ('runtime_hash','world_hash','graph_hash')) or exp.runtime_hash!=diagnosis['runtime_hash']:raise ValueError('Diagnosis physical identity differs')
        if cfg!=parent['config'] or cfg['disabled_rules'] or cfg['rollbacks'] or cfg['fixed']['any_hot_J']!=.1517:raise ValueError('Diagnosis must start at all-channel J1517')
        if diagnosis.get('version')=='reference2-ownership-off/1':
            if cfg['fixed'].get('endogenous_time_scale')!=.8 or hashlib.sha256((ROOT/diagnosis['reference_record']).read_bytes()).hexdigest()!=diagnosis['reference_record_sha256']:raise ValueError('Reference2 identity/clock differs')
            if hashlib.sha256((ROOT/diagnosis['config_snapshot']).read_bytes()).hexdigest()!=diagnosis['config_sha256'] or read(ROOT/diagnosis['config_snapshot'])!=cfg:raise ValueError('Reference2 scientific config differs')
            if parent['profile_sha256']!=diagnosis['profile_sha256'] or hashlib.sha256((ROOT/diagnosis['calibration_profile']).read_bytes()).hexdigest()!=diagnosis['calibration_profile_sha256']:raise ValueError('Reference2 measurement profile differs')
        cfg=deepcopy(cfg);cfg['disabled_rules']=['ownership']
    reference2_diagnosis=bool(diagnosis and diagnosis.get('version')=='reference2-ownership-off/1')
    temporal=None
    if args.time_scale_protocol:
        temporal=read(ROOT/args.time_scale_protocol)
        kind=temporal.get('version')
        if kind=='endogenous-time-scale10/1':
            temporal_rate=.1;before_rate=1.
            if temporal.get('change')!={'fixed.endogenous_time_scale':[1.,.1]} or 'endogenous_time_scale' in cfg['fixed']:raise ValueError('Original tenfold protocol changed')
        elif kind=='land-clock-calibration/1':
            temporal_rate=temporal['candidate_rate'];before_rate=cfg['fixed'].get('endogenous_time_scale',1.)
            if not isinstance(temporal_rate,(int,float)) or isinstance(temporal_rate,bool) or not .1<temporal_rate<1. or temporal.get('change')!={'fixed.endogenous_time_scale':[before_rate,temporal_rate]}:raise ValueError('Land calibration permits one explicit intermediate clock only')
            if before_rate!=.1 or parent['runtime_hash']!=exp.runtime_hash:raise ValueError('Land calibration requires the retained slow10 current physical runtime')
            for name,digest in temporal['comparison_files'].items():
                if hashlib.sha256((ROOT/temporal['comparison_run']/name).read_bytes()).hexdigest()!=digest:raise ValueError('Land calibration original-speed comparison changed')
            if hashlib.sha256((ROOT/temporal['calibration_profile']).read_bytes()).hexdigest()!=temporal['calibration_profile_sha256']:raise ValueError('Land calibration profile changed')
            if hashlib.sha256((source_run/'inputs/registered_world/regional_targets.json').read_bytes()).hexdigest()!=temporal['original_target_sha256']:raise ValueError('Original target split binding changed')
        else:raise ValueError('Unknown explicit time-scale protocol')
        if source_run!=ROOT/temporal['source_run'] or parent['runtime_hash']!=temporal['source_runtime_hash'] or exp.runtime_hash!=temporal['runtime_hash']:raise ValueError('Time-scale old/new runtime binding differs')
        for name,digest in temporal['source_files'].items():
            if hashlib.sha256((source_run/name).read_bytes()).hexdigest()!=digest:raise ValueError('Time-scale source differs: '+name)
        if any(parent[k]!=temporal[k] for k in ('world_hash','graph_hash')) or cfg!=parent['config'] or cfg['disabled_rules'] or cfg['rollbacks']:raise ValueError('Time scale must start at unchanged all-channel source')
        cfg=deepcopy(cfg);cfg['fixed']['endogenous_time_scale']=temporal_rate
    merchant=None
    if args.merchant_protocol:
        merchant=read(ROOT/args.merchant_protocol)
        expected_change={'fixed.merchant_market_pulse':[None,28.],'fixed.merchant_market_wake':[None,True],'fixed.merchant_market_receipt_gain':[None,1.]}
        if merchant.get('version')!='merchant-market-activation/1' or merchant.get('change')!=expected_change:raise ValueError('Unknown merchant mechanism protocol')
        if source_run!=ROOT/merchant['source_run'] or parent['runtime_hash']!=merchant['source_runtime_hash'] or exp.runtime_hash!=merchant['runtime_hash']:raise ValueError('Merchant old/new runtime binding differs')
        for name,digest in merchant['source_files'].items():
            if hashlib.sha256((source_run/name).read_bytes()).hexdigest()!=digest:raise ValueError('Merchant source changed: '+name)
        if cfg!=parent['config'] or cfg['disabled_rules']!=['ownership'] or cfg['rollbacks'] or cfg['fixed']['endogenous_time_scale']!=.8 or cfg['fixed']['any_hot_J']!=.1517 or cfg['fixed']['market_phase_gain']!=.16:raise ValueError('Merchant experiment must retain ownership off and original land/native-market controls')
        for key in ('world_hash','graph_hash','profile_sha256'):
            if parent[key]!=merchant[key]:raise ValueError('Merchant input identity differs: '+key)
        for key,digest_key in [('reference_record','reference_record_sha256'),('calibration_profile','calibration_profile_sha256')]:
            if hashlib.sha256((ROOT/merchant[key]).read_bytes()).hexdigest()!=merchant[digest_key]:raise ValueError('Merchant protected reference/profile differs')
        cfg=deepcopy(cfg)
        for field,value in [('merchant_market_pulse',28.),('merchant_market_wake',True),('merchant_market_receipt_gain',1.)]:
            if field in cfg['fixed']:raise ValueError('Merchant source must have original default-off configuration')
            cfg['fixed'][field]=value
    merchant_active=bool(cfg['fixed'].get('merchant_market_pulse',0.))
    ownership_relay = protocol is not None and protocol['version'] in (*OWNERSHIP_RELAY_PROTOCOLS, COUNTRY_CAP_PROTOCOL)
    if not protocol:
        relay_version = next((version for version, (_, fixed) in OWNERSHIP_RELAY_PROTOCOLS.items()
                              if cfg['fixed'].get('ownership_mode') == fixed['ownership_mode']), None)
        if relay_version:
            relay_protocol_path = ROOT/parent['candidate_protocol']
            ownership_relay = (read(relay_protocol_path)['version'] == relay_version
                               and hashlib.sha256(relay_protocol_path.read_bytes()).hexdigest() == parent['candidate_protocol_sha256'])
            if not ownership_relay:
                raise ValueError('Ownership relay reproduction requires its registered protocol')
    exp.config=cfg;exp.frozen_hash=canonical_hash(dict(parent_manifest=hashlib.sha256(parent_path.read_bytes()).hexdigest(),config=cfg,runtime=exp.runtime_hash))
    from .registered_world import bind
    saved_world_inputs=bind(exp,out,source_run,protocol)
    archive_rel=cfg['fixed'].get('regional_merchant_archive')
    if archive_rel:
        archive_sha=cfg['fixed'].get('regional_merchant_archive_sha256')
        source_archive=(source_run/'inputs/regional_merchant_archive.json.gz')
        if not (args.reproduce_run and source_archive.exists()):
            source_archive=ROOT/archive_rel
        actual_archive_sha=hashlib.sha256(source_archive.read_bytes()).hexdigest()
        if archive_sha and actual_archive_sha!=archive_sha:
            raise ValueError('Regional merchant archive SHA-256 mismatch before binding')
        target_archive=out/'inputs/regional_merchant_archive.json.gz'
        target_archive.parent.mkdir(parents=True,exist_ok=True)
        if target_archive.exists():
            if hashlib.sha256(target_archive.read_bytes()).hexdigest()!=actual_archive_sha:
                raise ValueError('Never overwrite differing regional merchant archive input')
        elif source_archive.resolve()!=target_archive.resolve():
            shutil.copyfile(source_archive,target_archive)
    timeline=exp.timeline('R',0,True);assert timeline.hash==(protocol or {}).get('world_hash',parent['world_hash']);assert exp.graph_hash==parent['graph_hash']
    profile_path=(out/'inputs/registered_world/measurement_targets_v1.json') if saved_world_inputs else ROOT/'tools/obsession_sim/measurement_targets_v1.json'
    profile=read(profile_path);assert all(r['split']=='fit' for r in profile['targets'])
    bundle=runtime.code_bundle();bundle['observer_source']={p.name:dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),source=p.read_text()) for p in ((Path(__file__),ROOT/'tools/obsession_sim/measurement.py',ROOT/'tools/obsession_sim/bridge_observer.py') if cfg['fixed'].get('market_output_curve')=='phase_late_blend' else (Path(__file__),ROOT/'tools/obsession_sim/measurement.py'))}
    if cfg['fixed'].get('market_tradition'):
        for name in ('tradition_observer.py','tradition_full.py','registered_world.py'):
            path=ROOT/'tools/obsession_sim'/name;bundle['observer_source'][name]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source=path.read_bytes().decode('utf-8'))
    if temporal or reference2_diagnosis or merchant_active:
        path=ROOT/'tools/obsession_sim/adjacency_boundary_world.py';bundle['observer_source'][path.name]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source=path.read_text(encoding='utf-8'))
    if (temporal and temporal.get('version')=='land-clock-calibration/1') or reference2_diagnosis or merchant_active:
        path=ROOT/'tools/obsession_sim/land_calibration_observer.py';bundle['observer_source'][path.name]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source=path.read_text(encoding='utf-8'))
    if merchant_active:
        path=ROOT/'tools/obsession_sim/merchant_market_observer.py';bundle['observer_source'][path.name]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source=path.read_text(encoding='utf-8'))
    if cfg['fixed'].get('market_positive_output')=='heat_level':
        path=ROOT/'tools/obsession_sim/heat_level_preflight.py';bundle['observer_source'][path.name]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source=path.read_text(encoding='utf-8-sig'))
    write(out/'source_bundle.json',bundle)
    manifest=dict(config=cfg,world_hash=timeline.hash,graph_hash=exp.graph_hash,runtime_hash=exp.runtime_hash,profile_sha256=hashlib.sha256(profile_path.read_bytes()).hexdigest(),source_bundle_sha256=hashlib.sha256((out/'source_bundle.json').read_bytes()).hexdigest(),parent_manifest_sha256=hashlib.sha256(parent_path.read_bytes()).hexdigest(),seed=0,months=args.months,change={} if args.current or args.reproduce_run else {'fixed.local_excitable_eps':[.002,args.epsilon]},reproduction=bool(args.current or args.reproduce_run),scope='fit-only; diagnostic candidates never enter formal scores')
    if temporal:manifest.update(change=temporal['change'],reproduction=False,time_scale_protocol=args.time_scale_protocol,time_scale_protocol_sha256=hashlib.sha256((ROOT/args.time_scale_protocol).read_bytes()).hexdigest(),comparison_run=temporal['source_run'],source_runtime_hash=temporal['source_runtime_hash'],scope='Tenfold endogenous time stretch; all channels active; calendar historical facts and discrete remote inputs unchanged; original scoring definitions')
    if temporal and temporal.get('version')=='land-clock-calibration/1':manifest.update(comparison_run=temporal['comparison_run'],scope='User-authorized core land-region clock calibration; normal channels; original formal splits preserved; Egypt independent monthly calibration role')
    if merchant:manifest.update(change=merchant['change'],reproduction=False,merchant_protocol=args.merchant_protocol,merchant_protocol_sha256=hashlib.sha256((ROOT/args.merchant_protocol).read_bytes()).hexdigest(),comparison_run=merchant['source_run'],source_runtime_hash=merchant['source_runtime_hash'],scope='Merchant-to-market strong intervention; source ownership off retained; normal factual chronology and unchanged original scoring definitions')
    if diagnosis:manifest.update(change=diagnosis['change'],reproduction=False,diagnostic_protocol=args.diagnostic_protocol,diagnostic_protocol_sha256=hashlib.sha256((ROOT/args.diagnostic_protocol).read_bytes()).hexdigest(),diagnostic_baseline=diagnosis['source_run'],scope='Single ownership-off diagnostic; retained current and scoring definitions unchanged')
    if saved_world_inputs:manifest['saved_world_inputs']=saved_world_inputs
    if args.reproduce_run:manifest['reproduction_of']=args.reproduce_run
    manifest['playback_visibility']='all locations; user-authorized display only; fit-only scoring' if args.unmasked_playback else 'holdout masked'
    if protocol:
        manifest.update(change=protocol['change'],reproduction=False,candidate_protocol=args.candidate_protocol,candidate_protocol_sha256=hashlib.sha256((ROOT/args.candidate_protocol).read_bytes()).hexdigest())
    elif ownership_relay:
        manifest.update(candidate_protocol=parent['candidate_protocol'], candidate_protocol_sha256=parent['candidate_protocol_sha256'])
    if protocol and protocol['version'] in ('merchant-market-retention/1', 'merchant-location-accumulation/1', 'market-low-heat-fatigue/1', 'regional-merchant-network/1', 'capacity-ceiling-preemption/1', HYSTERESIS_PROTOCOL, COUNTRY_CAP_PROTOCOL, *OWNERSHIP_RELAY_PROTOCOLS):
        manifest.update(comparison_run=protocol['parent_run'], source_runtime_hash=protocol['source_runtime_hash'])
    if protocol and protocol['version']=='regional-merchant-network/1':
        manifest.update(source_world_hash=protocol['source_world_hash'])
    if args.integration_check:manifest.update(integration_check=True,scope='Explicit candidate integration/export check; not a full scientific trial')
    write(out/'run_started.json',manifest);captured=[];original=runtime.StructuralRun;begin=time.perf_counter();last=[begin]
    def construct(*a,**kw):
        kw['end_month']=args.months
        run=original(*a,**kw);captured.append(run);diagnostic=RunMetrics(exp.graph,profile['targets']);run.dose_diagnostic=diagnostic;diagnostic.kind='milestones_only'
        run.dose_inputs=[];run.dose_city={};run.gate_annual={}
        run.market_count_diagnostics={good:[] for good in ('coffee','tea','tobacco')}
        run.market_count_pending={}
        if cfg['fixed'].get('market_output_curve')=='phase_late_blend':
            from .bridge_observer import BridgeObserver
            run.bridge_observer=BridgeObserver(run,exp.graph,args.months)
        if cfg['fixed'].get('market_internal_mode')=='dynamic':
            markets=len(run.timeline.market_names)
            run.market_state_arrays={good+'_'+field:np.empty((args.months,markets),dtype=np.int32 if field=='N' else np.float64) for good in ('coffee','tea','tobacco') for field in ('N','x','f','D','actual_D','I','delta_x')}
            run.market_state_names=list(run.timeline.market_names)
            if cfg['fixed'].get('market_output_curve') in ('phase_delta','phase_bounded','phase_late_blend'):
                run.market_sync_nodes={}
                for label,center in [('London',381),('Lisbon',2708),('Venice',18378)]+([('Madrid',exp.graph.names.index('madrid'))] if cfg['fixed'].get('market_tradition') else []):
                    market=int(run.state.market[center]);nodes=np.flatnonzero((run.state.market==market)&~run.sims['coffee'].zone_mask)
                    run.market_sync_nodes[label]=dict(market=market,nodes=nodes,last_members=np.flatnonzero((run.state.market==market)&(run.state.owner>=0)&~run.sims['coffee'].zone_mask).tolist(),names=[run.graph.names[v] if hasattr(run,'graph') else exp.graph.names[v] for v in nodes])
                run.market_sync_arrays={label+'_'+field:np.empty((args.months,len(row['nodes'])),dtype=np.float64 if field in ('x','f') else np.int32) for label,row in run.market_sync_nodes.items() for field in ('x','f','owner','market','eligible')}
                run.market_sync_membership_changes={label:[] for label in run.market_sync_nodes}

        if cfg['fixed'].get('market_internal_mode') in ('count','dynamic'):
            for good, sim in run.sims.items():
                terms=sim.local_terms
                def observed_terms(v,p,retention,old=None,good=good,sim=sim,terms=terms):
                    result=terms(v,p,retention,old)
                    row=run.market_count_pending.setdefault((good,sim.t),dict(services=0,positive_services=0,cold_positive_services=0,offered_total=0.,max_offered=0.,negative_services=0,negative_cold_services=0,positive_offered_total=0.,negative_offered_total=0.,min_offered=0.,positive_offer_net_writes=0,negative_offer_net_writes=0,negative_offer_cooling_writes=0,negative_offer_heating_writes=0,net_delta_during_negative_offer=0.))
                    amount=float(result[2]);row['services']+=1;row['positive_services']+=amount>0;row['cold_positive_services']+=int(amount>0 and (sim.x[v] if old is None else old)<1)
                    row['offered_total']+=amount;row['max_offered']=max(row['max_offered'],amount)
                    sim._observed_market_offer=amount
                    row['negative_services']+=int(amount<0);row['negative_cold_services']+=int(amount<0 and (sim.x[v] if old is None else old)<1)
                    row['positive_offered_total']+=max(0.,amount);row['negative_offered_total']+=min(0.,amount);row['min_offered']=min(row['min_offered'],amount)

                    return result
                sim.local_terms=observed_terms
                if cfg['fixed'].get('market_output_curve') in ('phase_delta','phase_bounded','phase_late_blend'):
                    serve=sim._serve
                    def observed_serve(t,good=good,sim=sim,serve=serve):
                        v=sim.head;before=float(sim.x[v]);sim._observed_market_offer=None
                        answer=serve(t);amount=sim._observed_market_offer
                        if amount is not None:
                            row=run.market_count_pending[(good,t)];after=float(sim.x[v]);changed=after!=before
                            if amount>0:row['positive_offer_net_writes']+=int(changed)
                            if amount<0:
                                row['negative_offer_net_writes']+=int(changed);row['negative_offer_cooling_writes']+=int(after<before);row['negative_offer_heating_writes']+=int(after>before)
                                row['net_delta_during_negative_offer']+=after-before
                        return answer
                    sim._serve=observed_serve

        for good,sim in run.sims.items():
            masked=[] if args.unmasked_playback else sorted(set().union(*(set(resolve_nodes(exp.graph,row)) for row in exp.targets if row['split']=='holdout' and row['good']==good)))
            run.gate_annual[good]=dict(nodes=sim.n,frames=[],x_frames=[],fatigue_frames=[],owner_frames=[],masked_nodes=masked,custom_nodes=sorted(sim.zones),custom_values={str(v):value for v,value in sim.zones.items()},x_step=100/65535)
        if cfg['fixed'].get('market_tradition'):
            for good,sim in run.sims.items():run.gate_annual[good].update(initial_origin_nodes=np.flatnonzero(sim.origin_node_mask).tolist(),origin_market_ids=[run.timeline.market_names[j] for j in np.flatnonzero(sim.origin_market_mask)],origin_semantics='opening x0/f1 only; subsequent universal full-fatigue receiving gate, no identity lock')
        masked_coffee=set(run.gate_annual['coffee']['masked_nodes']);run.yemen_nodes=[v for v in range(exp.graph.n) if exp.graph.attrs['area'][v] in ('north_yemen_area','south_yemen_area') and v not in masked_coffee];run.yemen_months=[];run.yemen_hot_counts=[];run.yemen_hot_bits=[]
        run.region_monthly={}
        for target_id in ('coffee_4','tobacco_9')+ (('tea_5',) if cfg['fixed'].get('market_tradition') else ()):
            target=next(row for row in exp.targets if row['id']==target_id);assert target['split']=='fit' and target['grade'] in ('A','B') and target.get('scored',True);nodes=resolve_nodes(exp.graph,target);assert not set(nodes)&set(run.gate_annual[target['good']]['masked_nodes'])
            weights=run.state.population[nodes].copy();run.region_monthly[target_id]=dict(good=target['good'],selector=target['where'],nodes=nodes,names=[exp.graph.names[v] for v in nodes],months=[],hot_counts=[],shares=[],attained_population=[],total_population=[],met_half=[],hot_bits=[],population_versions=[dict(from_month=0,values=weights.tolist())],_last_population=weights,bitorder='little',threshold=20,phase='same effective month-end values and current population as formal observer')
        run.dose_relay={str(v):dict(nodes=sorted({v}|set(exp.graph.incoming[v])),source_start=None,months=[],x=[],fatigue=[]) for v in (7348,2708,381)}
        if protocol:
            distance={7348:0};queue=deque([7348])
            while queue:
                v=queue.popleft()
                if distance[v]>=6:continue
                for u in exp.graph.incoming[v]:
                    if u not in distance:distance[u]=distance[v]+1;queue.append(u)
            run.origin_front={str(v):dict(node=v,name=exp.graph.names[v],hop=h,positive=None,six=None,hot=None) for v,h in distance.items()}
        for row in profile['targets']:
            if 'names' in row:
                v=resolve_nodes(exp.graph,row)[0];neighbors=list(exp.graph.incoming[v]);run.dose_city[row['id']]=dict(node=v,good=row['good'],neighbors=neighbors,first_positive=None,first20=None,max_simultaneous_hot=0,first_all_hot=None,all_hot_months=0)
        for label,v in [('tea_abakasnk',5787),('tea_sarai',5243)]:
            run.dose_city[label]=dict(node=v,good='tea',neighbors=list(exp.graph.incoming[v]),first_positive=None,first20=None,max_simultaneous_hot=0,first_all_hot=None,all_hot_months=0)
        for good,sim in run.sims.items():
            inject=sim.inject
            def input_observe(v,amount,kind,source=None,sim=sim,good=good,inject=inject):
                old=float(sim.x[v]);answer=inject(v,amount,kind,source)
                row=dict(month=int(sim.t),good=good,node=int(v),kind=kind,requested=float(amount),accepted=bool(answer),old_x=old,new_x=float(sim.x[v]),actual_delta=float(sim.x[v])-old,source=source)
                if run.intercontinental_enclave_relay and kind == 'ownership':
                    row['location_full_fatigue'] = sim.full_fatigue_blocked(v)
                run.dose_inputs.append(row)
                return answer
            sim.inject=input_observe
            if run.intercontinental_enclave_relay:
                def observe_ownership_skip(v,amount,source,sim=sim,good=good):
                    x=float(sim.eff(v))
                    run.dose_inputs.append(dict(month=int(sim.t),good=good,node=int(v),kind='ownership',
                                                requested=float(amount),accepted=False,old_x=x,new_x=x,actual_delta=0.,
                                                source=source,location_skipped='stage2',
                                                location_full_fatigue=sim.full_fatigue_blocked(v)))
                sim.observe_ownership_skip=observe_ownership_skip
        if cfg['fixed'].get('market_tradition'):
            from .tradition_observer import TraditionObserver
            run.tradition_observer=TraditionObserver(run,exp.graph,args.months)
        if temporal or reference2_diagnosis or merchant_active:
            from .adjacency_boundary_world import Probe
            run.temporal_probe=Probe(run,exp.graph,args.months)
        if (temporal and temporal.get('version')=='land-clock-calibration/1') or reference2_diagnosis or merchant_active:
            from .land_calibration_observer import LandCalibrationObserver
            run.land_calibration=LandCalibrationObserver(run,exp.graph,(read(ROOT/merchant['calibration_profile']) if merchant else read(source_run/'land_calibration.json')['profile']) if merchant_active else read(ROOT/(diagnosis if reference2_diagnosis else temporal)['calibration_profile']))
        if merchant_active:
            from .merchant_market_observer import MerchantMarketObserver
            run.merchant_observer=MerchantMarketObserver(run,args.months)
        observe=run.metrics.observe
        def observer(month,r,diagnostics):
            observe(month,r,diagnostics);diagnostic.observe(month,r,diagnostics)
            if hasattr(r,'tradition_observer'):r.tradition_observer.observe(month)
            if hasattr(r,'temporal_probe'):r.temporal_probe.observe(month,diagnostics)
            if hasattr(r,'land_calibration'):r.land_calibration.observe(month,diagnostics[3])
            if hasattr(r,'merchant_observer'):r.merchant_observer.observe(month,diagnostics[3])
            values=diagnostics[3]
            if cfg['fixed'].get('market_internal_mode') in ('count','dynamic'):
                for good,sim in r.sims.items():
                    row=r.market_count_pending.pop((good,month),dict(services=0,positive_services=0,cold_positive_services=0,offered_total=0.,max_offered=0.,negative_services=0,negative_cold_services=0,positive_offered_total=0.,negative_offered_total=0.,min_offered=0.,positive_offer_net_writes=0,negative_offer_net_writes=0,negative_offer_cooling_writes=0,negative_offer_heating_writes=0,net_delta_during_negative_offer=0.))
                    row.update(month=month,snapshot_month=sim.market_strength_month,hot_locations=int(sim.market_hot_count.sum()),hot_markets=int(np.count_nonzero(sim.market_hot_count)),max_count=int(sim.market_hot_count.max()),max_market_strength=float(sim.market_strength.max()))
                    if month%12==0:row['market_hot_counts']=sim.market_hot_count.tolist()
                    r.market_count_diagnostics[good].append(row)
                    if cfg['fixed'].get('market_internal_mode')=='dynamic':
                        for field,array in [('N',sim.market_hot_count),('x',sim.market_x),('f',sim.market_fatigue),('D',sim.market_drive),('actual_D',sim.market_actual_drive),('I',sim.market_strength),('delta_x',sim.market_delta)]:r.market_state_arrays[good+'_'+field][month]=array
                if hasattr(r,'market_sync_arrays'):
                    for label,row in r.market_sync_nodes.items():
                        r.market_sync_arrays[label+'_x'][month]=np.asarray(values['coffee'])[row['nodes']]
                        r.market_sync_arrays[label+'_f'][month]=r.sims['coffee'].fatigue[row['nodes']]
                        r.market_sync_arrays[label+'_owner'][month]=r.state.owner[row['nodes']]
                        r.market_sync_arrays[label+'_market'][month]=r.state.market[row['nodes']]
                        eligible=(r.state.market==row['market'])&(r.state.owner>=0)&~r.sims['coffee'].zone_mask
                        r.market_sync_arrays[label+'_eligible'][month]=eligible[row['nodes']]
                        current=np.flatnonzero(eligible).tolist();prior=row.get('last_members',row['nodes'].tolist())
                        if current!=prior:r.market_sync_membership_changes[label].append(dict(month=month,nodes=current))
                        row['last_members']=current

            if month%12==0 or month==args.months-1:
                for good,payload in r.gate_annual.items():
                    sim=r.sims[good];masked=np.asarray(payload['masked_nodes'],dtype=int);x=values[good];q=np.rint(np.clip(x,0,100)*65535/100).astype('<u2');q[masked]=0;fat=np.rint(np.clip(sim.fatigue,0,1)*255).astype(np.uint8);fat[masked]=0;owners=np.asarray(r.state.owner,dtype='<i4').copy();owners[masked]=-1;stages=list(sim.stage_string())
                    for v in set(masked.tolist())|set(np.flatnonzero(r.state.owner<0).tolist()):stages[int(v)]='a'
                    payload['frames'].append(dict(month=month,stages=''.join(stages)));payload['x_frames'].append(dict(month=month,values_b64=base64.b64encode(q.tobytes()).decode()));payload['fatigue_frames'].append(dict(month=month,values_b64=base64.b64encode(fat.tobytes()).decode()));payload['owner_frames'].append(dict(month=month,values_b64=base64.b64encode(owners.tobytes()).decode()))
            hot=np.asarray(values['coffee'])[r.yemen_nodes]>=20;r.yemen_months.append(month);r.yemen_hot_counts.append(int(hot.sum()));r.yemen_hot_bits.append(base64.b64encode(np.packbits(hot,bitorder='little').tobytes()).decode())
            for target_id,region in r.region_monthly.items():
                weights=r.state.population[region['nodes']];hot,attained,total,met=scope_sample(values[region['good']][region['nodes']],weights)
                if not np.array_equal(weights,region['_last_population']):region['population_versions'].append(dict(from_month=month,values=weights.tolist()));region['_last_population']=weights.copy()
                region['months'].append(month);region['hot_counts'].append(int(hot.sum()));region['shares'].append(attained/total if total>0 else None);region['attained_population'].append(attained);region['total_population'].append(total);region['met_half'].append(met);region['hot_bits'].append(base64.b64encode(np.packbits(hot,bitorder='little').tobytes()).decode())
                if met:assert target_id in r.metrics.arrivals
            coffee=r.sims['coffee']
            if protocol:
                for key,row in r.origin_front.items():
                    x=float(values['coffee'][row['node']])
                    for label,met in (('positive',x>0),('six',x>=6),('hot',x>=20)):
                        if met and row[label] is None:row[label]=month
            for center,relay in r.dose_relay.items():
                v=int(center)
                if relay['source_start'] is None and coffee.sources.get(v,0)>0:relay['source_start']=month
                relay['months'].append(month);relay['x'].append([float(coffee.x[u]) for u in relay['nodes']]);relay['fatigue'].append([float(coffee.fatigue[u]) for u in relay['nodes']])
            for city in run.dose_city.values():
                x=values[city['good']];v=city['node']
                if city['first_positive'] is None and x[v]>0:city['first_positive']=month
                if city['first20'] is None and x[v]>=20:city['first20']=month
                count=int(np.count_nonzero(x[city['neighbors']]>=20));city['max_simultaneous_hot']=max(city['max_simultaneous_hot'],count)
                if city['neighbors'] and count==len(city['neighbors']):
                    city['all_hot_months']+=1
                    if city['first_all_hot'] is None:city['first_all_hot']=month
            if time.perf_counter()-last[0]>=60:
                last[0]=time.perf_counter();data=dict(month=month,year=1337+month/12,elapsed_seconds=last[0]-begin,fit_AB_arrivals=sum(row['grade'] in ('A','B') and row['split']=='fit' and row.get('scored',True) and row['id'] in r.metrics.arrivals for row in r.metrics.targets),fit_AB_denominator=24,diagnostic_arrivals=len(diagnostic.arrivals),diagnostic_denominator=24,city_first20={k:v['first20'] for k,v in run.dose_city.items()},city_first20_year={k:1337+v['first20']/12 if v['first20'] is not None else None for k,v in run.dose_city.items()})
                if protocol and protocol['version'] in ('merchant-market-retention/1', 'merchant-location-accumulation/1', 'market-low-heat-fatigue/1', 'regional-merchant-network/1', 'capacity-ceiling-preemption/1', HYSTERESIS_PROTOCOL, COUNTRY_CAP_PROTOCOL, *OWNERSHIP_RELAY_PROTOCOLS):
                    market = r.market_sync_nodes['Lisbon']['market']
                    arrays = r.merchant_observer.arrays
                    native = arrays['tea_native_market_x'][:month+1, market]
                    x = arrays['tea_market_x'][:month+1, market]
                    z = x / 100.
                    fatigue = arrays['tea_market_f'][:month+1, market]
                    threshold = cfg['fixed']['local_excitable_T']
                    excited = np.flatnonzero((z > threshold) & ((1.-z)*(z-threshold) > fatigue))
                    live = np.flatnonzero(native >= cfg['fixed']['theta'])
                    data['lisbon_tea'] = dict(x=float(x[-1]), max_x=float(x.max()),
                        first_excitable_month=int(excited[0]) if excited.size else None,
                        first_native_source_month=int(live[0]) if live.size else None)
                    if protocol['version']=='merchant-location-accumulation/1':
                        probe = r.temporal_probe
                        row = probe.groups['lisbon']
                        center = row['center']
                        location = probe.arrays['tea']['end_x'][:month+1, probe.index[center]]
                        first20 = probe.first20['tea']
                        first_hop1 = min((first20[str(v)] for v in row['hop1'] if str(v) in first20), default=None)
                        first_hop2 = min((first20[str(v)] for v in row['hop2'] if str(v) in first20), default=None)
                        data['lisbon_tea'].update(location_x=float(location[-1]), location_peak_x=float(location.max()),
                            first_location_20=first20.get(str(center)), first_hop1_20=first_hop1, first_hop2_20=first_hop2)
                if protocol and protocol['version'] in ('market-low-heat-fatigue/1', 'regional-merchant-network/1', 'capacity-ceiling-preemption/1', HYSTERESIS_PROTOCOL, COUNTRY_CAP_PROTOCOL, *OWNERSHIP_RELAY_PROTOCOLS):
                    probe = r.merchant_observer
                    data['iberian_tea'] = {}
                    for site in ('sevilla','burgos'):
                        node = exp.graph.names.index(site)
                        market = int(r.state.market[node])
                        native = probe.arrays['tea_native_market_x'][:month+1,market]
                        x = probe.arrays['tea_market_x'][:month+1,market]
                        crossed = np.flatnonzero(native >= cfg['fixed']['theta'])
                        data['iberian_tea'][site] = dict(x=float(x[-1]),peak=float(x.max()),
                            first_native20=int(crossed[0]) if crossed.size else None)
                if protocol and protocol['version'] in ('regional-merchant-network/1', 'capacity-ceiling-preemption/1', HYSTERESIS_PROTOCOL, COUNTRY_CAP_PROTOCOL, *OWNERSHIP_RELAY_PROTOCOLS):
                    probe = r.merchant_observer
                    data['north_germany_tea'] = {}
                    sites = ('lubeck','cologne','nuremberg','london') if protocol['version']=='capacity-ceiling-preemption/1' else ('lubeck','cologne','nuremberg')
                    tea_sim = r.sims['tea']
                    for site in sites:
                        node = exp.graph.names.index(site)
                        market = int(r.state.market[node])
                        native = probe.arrays['tea_native_market_x'][:month+1,market]
                        x = probe.arrays['tea_market_x'][:month+1,market]
                        crossed = np.flatnonzero(native >= cfg['fixed']['theta'])
                        row_ng = dict(x=float(x[-1]),native_x=float(native[-1]),peak=float(x.max()),
                            first_native20=int(crossed[0]) if crossed.size else None)
                        if protocol['version'] == 'capacity-ceiling-preemption/1':
                            row_ng['location_x'] = float(tea_sim.eff(node))
                        data['north_germany_tea'][site] = row_ng
                write(out/'progress.json',data);print(json.dumps(data),flush=True)
        run.metrics.observe=observer
        return run
    runtime.StructuralRun=construct
    try: result=exp.one('R','S',0,params=cfg['params'],omit_wc=True,fit_only=True,frames=0,disabled_rules=cfg['disabled_rules'])
    finally:runtime.StructuralRun=original
    assert len(captured)==1
    run=captured[0]
    if temporal:
        assert not run.disabled_rules and run.config['fixed']['endogenous_time_scale']==temporal_rate
        selected=out/'selected99';selected.mkdir();run.temporal_probe.save(selected)
        write(out/'time_scale_execution.json',dict(actual_disabled_rules=sorted(run.disabled_rules),actual_config=run.config,source_run=temporal['source_run'],months=args.months,source_duration_calendar_months=cfg['fixed']['origin_duration']/temporal_rate,source_amount_calendar=cfg['fixed']['origin_amount']*temporal_rate,effective_market_time_scale=cfg['fixed']['market_time_scale']*temporal_rate,service_complete=all(sim.t==args.months for sim in run.sims.values())))
    if reference2_diagnosis or merchant_active:
        selected=out/'selected99';selected.mkdir();run.temporal_probe.save(selected)
    if hasattr(run,'land_calibration'):run.land_calibration.save(out,result)
    if merchant_active:
        assert 0 < run.config['fixed']['merchant_market_receipt_gain'] <= 1. and run.config['fixed']['market_phase_gain']==.16 and run.config['fixed']['merchant_market_pulse']>0
        ownership_calls = sum(e['kind']=='ownership' for e in run.dose_inputs)
        if ownership_relay:
            assert run.disabled_rules == set()
        else:
            assert run.disabled_rules == {'ownership'} and ownership_calls == 0
        run.merchant_observer.save(out)
        def serial(value):
            if isinstance(value,set):return sorted(value)
            return _json_scalar(value)
        for name,value in [('merchant_market_ledger',{g:s.merchant_market_ledger for g,s in run.sims.items()}),('merchant_evidence_catalog',{g:s.merchant_evidence_catalog for g,s in run.sims.items()}),('merchant_pending_end',{g:s.merchant_market_pending for g,s in run.sims.items()})]:
            (out/(name+'.json.gz')).write_bytes(gzip.compress(json.dumps(value,ensure_ascii=False,default=serial,separators=(',',':')).encode('utf-8'),mtime=0))
        write(out/'merchant_fact_counts.json',dict(legacy_location_contact_inputs=dict(run.fact_contact_inputs),market_scope_inputs=dict(run.fact_contact_market_inputs),market_scope_by_good={g:dict(v) for g,v in run.fact_contact_market_by_good.items()},semantics='Two distinct scopes; market batches are not additional merchant trips'))
        write(out/'merchant_execution.json',dict(actual_config=run.config,actual_disabled_rules=sorted(run.disabled_rules),months=args.months,service_complete=all(front==served for s in run.sims.values() for _,front,served in s.calendar_service_audit),ownership_calls=ownership_calls,market_positive_output=run.config['fixed'].get('market_positive_output','phase_delta'),market_heat_level_rate=run.config['fixed'].get('market_heat_level_rate'),market_heat_rise_per_month=run.config['fixed'].get('market_heat_rise_per_month',0.),native_phase_gain=run.config['fixed']['market_phase_gain'],merchant_receipt_gain=run.config['fixed']['merchant_market_receipt_gain'],pulse=run.config['fixed']['merchant_market_pulse'],merchant_market_wake=run.config['fixed'].get('merchant_market_wake',False),max_per_market_month=not cfg['fixed'].get('merchant_market_live_source',False),next_month_delivery=True,component_fatigue_gate=True,external_pulse_calendar_not_clock_scaled=True,**(dict(receipt_merge='sum_per_market_month',source_reader='native_market_x_or_origin',source_threshold=cfg['fixed']['theta'],zero_fatigue_self_excitation_threshold=100*cfg['fixed']['local_excitable_T']) if cfg['fixed'].get('merchant_market_live_source') else {})))
        if run.capital_ownership_relay:
            breakdown = {
                good: [dict(direction=direction, country=country, target=target, calls=calls,
                            accepted=sim.ownership_acceptances[direction, country, target])
                       for (direction, country, target), calls in sorted(sim.ownership_calls.items())]
                for good, sim in run.sims.items()
            }
            assert sum(row['calls'] for rows in breakdown.values() for row in rows) == ownership_calls
            write(out/'ownership_delivery.json', breakdown)

    if diagnosis:
        assert run.disabled_rules=={'ownership'} and run.config['disabled_rules']==['ownership']
        assert not any(e['kind']=='ownership' for e in run.dose_inputs)
        write(out/'diagnostic_execution.json',dict(actual_disabled_rules=sorted(run.disabled_rules),actual_config=run.config,source_run=diagnosis['source_run'],months=args.months,service_complete=all(sim.t==args.months for sim in run.sims.values()),ownership_input_events=0,physical_runtime_unchanged=exp.runtime_hash==diagnosis['runtime_hash']))
    write(out/'result.json',result);write(out/'diagnostic.json',dict(arrivals=run.dose_diagnostic.arrivals,measurements=run.dose_diagnostic.measurements,cities=run.dose_city,violations=run.dose_diagnostic.violations));write(out/'inputs.json',run.dose_inputs);write(out/'relay_monthly.json',run.dose_relay)
    for good,payload in run.gate_annual.items():
        payload['origin']=dict(node=run.sims[good].origin_node,month=run.sims[good].origin_month) if run.sims[good].origin_node is not None else None
        (out/('annual_'+good+'.json.gz')).write_bytes(gzip.compress(json.dumps(payload,separators=(',',':')).encode(),mtime=0))
    write(out/'yemen_monthly.json',dict(nodes=run.yemen_nodes,names=[exp.graph.names[v] for v in run.yemen_nodes],months=run.yemen_months,hot_counts=run.yemen_hot_counts,packed_hot_base64=run.yemen_hot_bits,bitorder='little',threshold=20,phase='effective month-end x',observer_only=True))
    write(out/'region_monthly.json',{key:{k:v for k,v in value.items() if not k.startswith('_')} for key,value in run.region_monthly.items()})
    if cfg['fixed'].get('any_hot_adjacency',False):
        write(out/'any_hot_audit.json',dict(goods={g:dict(**sim.any_hot_audit,threshold=20,base_J=sim.any_hot_J,endogenous_time_scale=sim.endogenous_time_scale,calendar_offer_base=sim.any_hot_J*sim.endogenous_time_scale) for g,sim in run.sims.items()},semantics='All goods same single eligible witness; returned offer only when receive gate admits actual helper call; no count stacking'))
        run.tradition_observer.save(out)
    elif cfg['fixed'].get('coffee_any_hot_adjacency',False):
        write(out/'any_hot_audit.json',dict(**run.sims['coffee'].any_hot_audit,threshold=20,base_J=cfg['fixed']['coffee_any_hot_J'],snapshot='after world update, before prepare/inject/reaction; new hot/off effective next month',exposure_rule='Receiver affinity/policy only; competition remains in local reaction and internal market input',attribution='Actual snapshot eligible witness, not unique causal parent',U_note='Existing full-degree edge tariff retained as conservative bound; six U/node/month snapshot plus two per positive service and one positive-B cancellation operation added; not CPU/Jomini profiling'))
    if protocol and not args.integration_check:
        assert run.sims['coffee'].origin_node==7348
        remote=next((e for e in run.dose_inputs if e['good']=='coffee' and e['accepted'] and e['actual_delta']>0),None)
        write(out/'origin_front.json',dict(origin=7348,origin_month=run.sims['coffee'].origin_month,nodes=list(run.origin_front.values()),first_global_positive_external_coffee=remote,semantics='Effective month-end thresholds; fixed unweighted map hops, not physical distance'))
    if cfg['fixed'].get('market_tradition') or 'contact_market_readers' in cfg['fixed']:
        if cfg['fixed'].get('merchant_market_live_source'):
            semantics = 'Successful Bernoulli contacts from current pre-receipt native x at or above theta or explicit opening customs. Acquired markers do not qualify cold sources.'
        elif cfg['fixed'].get('market_tradition'):
            semantics = 'Successful Bernoulli trials; actual eligible marked sources may xM0, reverse destination unmarked; fixed dose before receiver acceptance'
        else:
            semantics = 'Successful Bernoulli contact trials; actual eligible hot sources; fixed dose before receiver acceptance'
        write(out/'contact_signal_diagnostics.json',dict(semantics=semantics,readers={g:sim.merchant_contact_reader for g,sim in run.sims.items()},records=run.contact_signal_diagnostics))
    if cfg['fixed'].get('market_internal_mode') in ('count','dynamic'):write(out/'market_count_diagnostics.json',dict(semantics='Month-start effective>=20 absolute count before source/remote/reaction; offered input is post-affinity/policy/B before saturation/eps, not net realized growth',goods=run.market_count_diagnostics))
    if cfg['fixed'].get('market_internal_mode')=='dynamic':
        np.savez_compressed(out/'market_state_monthly.npz',months=np.arange(args.months,dtype=np.int32),**run.market_state_arrays)
        write(out/'market_state_metadata.json',dict(phase=('World update/N snapshot, neutral reaction, full-fatigue receiving-gated drive, frozen output and marker latch; opening x0 and origin f1; others f0' if cfg['fixed'].get('market_tradition') else 'World update/N snapshot, neutral reaction/drive and frozen output; initial x/f zero'),market_names=run.market_state_names,numeric_parameters=dict(market_reaction_T=cfg['fixed']['local_excitable_T'],market_natural_cooling_scale=cfg['fixed'].get('market_natural_cooling_scale',1.),location_excitable_T=cfg['fixed']['local_excitable_T'],drive_per_hot=cfg['fixed']['market_count_per_location'],market_time_scale=run.sims['coffee'].market_time_scale,relative_market_time_scale=cfg['fixed'].get('market_time_scale',1.),endogenous_time_scale=cfg['fixed'].get('endogenous_time_scale',1.),market_positive_output=cfg['fixed'].get('market_positive_output','phase_delta'),market_heat_level_rate=cfg['fixed'].get('market_heat_level_rate'),market_heat_rise_per_month=cfg['fixed'].get('market_heat_rise_per_month',0.),merchant_market_pulse=cfg['fixed'].get('merchant_market_pulse',0.),merchant_market_receipt_gain=cfg['fixed'].get('merchant_market_receipt_gain'),merchant_market_event_wake=cfg['fixed'].get('merchant_market_wake',False),effective_market_time_scale=run.sims['coffee'].market_time_scale,calendar_drive_per_hot=run.sims['coffee'].market_time_scale*cfg['fixed']['market_count_per_location'],output_curve=cfg['fixed'].get('market_output_curve','level'),phase_gain=cfg['fixed'].get('market_phase_gain',.20),cooling_coefficient=cfg['fixed'].get('market_cooling_coefficient'),cooling_delta_scale=cfg['fixed'].get('market_cooling_delta_scale'),level_output_rate=cfg['params']['internal_rate']),fields=dict(N='current eligible location count before prepare/source/reaction',x='market x after reaction and drive, used for same-month output',f='market retained fatigue after reaction',D='offered calendar_drive_per_hot*N x points/calendar month; drive_per_hot is per internal market month',actual_D='accepted drive after reaction cutoff and drive clamp/eps',I=('Heat-level native positive=effective market_time_scale*market_heat_level_rate*smoothstep(clamp((supply_H-20)/80)); supply_H=native_Mx without limiter, otherwise min(native_Mx,previous_H+calendar rise). Independent phase_late_blend negative cooling. Merchant external remains receipt_gain*actual absorbed delta.' if cfg['fixed'].get('market_positive_output')=='heat_level' else 'curve from numeric_parameters: level/phase_delta/phase_bounded/phase_late_blend; late uses smoothstep(.2,.3) low-safe blend with normalized z4(1-z)8, negative dose multiplied by time scale and q evaluated using delta_x/time_scale; positive gain acts on actual delta_x; frozen before receiver affinity/policy/B'),native_and_merchant='Heat-level mode replaces only native positive derivative by market_time_scale*rate*smoothstep(clamp((supply_H-20)/80)), with optional calendar rise limiter independent of external pulses; cooling is independent and full-fatigue refuses positive components while retaining cooling. For merchant feature, native signed output is computed before external pulse with native stage/q; external positive delivery is separate and component-gated per receiver. Observer arrays expose native/merchant strength and actual delta; D remains native endogenous drive.',delta_x='signed phase modes: current post-reaction/drive x minus previous post-state; old level mode records zero'),npz_sha256=hashlib.sha256((out/'market_state_monthly.npz').read_bytes()).hexdigest(),bytes=(out/'market_state_monthly.npz').stat().st_size,months=args.months))
    if 'market_low_heat_fatigue_floor' in cfg['fixed']:
        metadata_path = out/'market_state_metadata.json'
        metadata = read(metadata_path)
        metadata['numeric_parameters']['market_low_heat_fatigue_floor'] = cfg['fixed']['market_low_heat_fatigue_floor']
        if 'market_stage3_fatigue_floor' in cfg['fixed']:
            metadata['numeric_parameters']['market_stage3_fatigue_floor'] = cfg['fixed']['market_stage3_fatigue_floor']
        metadata['positive_fatigue_gain'] = 'Floor through x=100T, smoothstep to 1 at theta; applied per market substep to new positive fatigue only. Retained fatigue and reaction terms unchanged.'
        write(metadata_path,metadata)
    if hasattr(run,'market_sync_arrays'):
        np.savez_compressed(out/'market_sync_monthly.npz',months=np.arange(args.months,dtype=np.int32),**run.market_sync_arrays)
        write(out/'market_sync_metadata.json',dict(phase='Real effective location x and private f after each actual monthly service; only diagnostic reads, no added scheduling',goods=['coffee'],cohort='Fixed1337 full noncustom city-market roster including initially unowned; per-month owner/market/eligible recorded; changed memberships listed. Current-market coverage only if no roster changes; otherwise use explicit fixed-cohort denominator',regions={label:dict(market_id=run.market_state_names[row['market']],nodes=row['nodes'].tolist(),names=row['names'],membership_changes=run.market_sync_membership_changes[label]) for label,row in run.market_sync_nodes.items()},npz_sha256=hashlib.sha256((out/'market_sync_monthly.npz').read_bytes()).hexdigest(),months=args.months))
    if hasattr(run,'bridge_observer'):run.bridge_observer.save(out,run.dose_inputs)
    write(out/'completed.json',dict(elapsed_seconds=time.perf_counter()-begin,months=args.months,manifest=manifest,service_complete=all(frontier==served for sim in run.sims.values() for _,frontier,served in sim.calendar_service_audit)))
    print('complete',time.perf_counter()-begin,flush=True)
if __name__=='__main__': main()
