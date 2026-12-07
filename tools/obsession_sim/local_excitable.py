"""Experimental calendar-month local excitation with per-location fatigue.

Conservative U schedule: scan=7/node (3 reads, 2 comparisons, 2 booleans);
active state/coefficients=16/node; substep=31/node (17 arithmetic, 2 sign
comparisons, 2 finite tests, 4 bounds tests, 6 boolean/reduction operations);
write+cutoff=6/node; wake/edge costs use existing queue ledger.
This is an explicit simulator primitive audit, not measured Jomini instructions.
"""
from __future__ import annotations
import base64
import numpy as np
from .structural import COUNTRY_CAP_MODE, PREEMPTION_MODES, RuleSimulation

def excitable_substep(z, f, *, h, heps, T, A=1., ban=1., barrier=0., beta=0.,
                       fatigue_scale=None, hot_slow=None, hot_multiplier=1., rule='retain', natural_cooling_scale=1.,
                       capacity=None, subthreshold_only_barrier=False, capacity_fatigue_scale=None):
    """Pure shared reaction, preserving the original location operation order."""
    if capacity is None:
        g=z*(1-z)*(z-T)
    else:
        cap_term=np.where(z<=capacity,1.-z/capacity,-(z-capacity))
        g=z*cap_term*(z-T)
    b_term=barrier*np.minimum(z,T)/100. if subthreshold_only_barrier else barrier*z/100.
    if natural_cooling_scale == 1.:
        # Preserve the archived default expression and operation order exactly.
        dz=A*np.maximum(g,0)+ban*(np.minimum(g,0)-f*z-b_term)
    else:
        # Scale only the cubic natural-negative term, never fatigue or barrier.
        dz=A*np.maximum(g,0)+ban*(natural_cooling_scale*np.minimum(g,0)-f*z-b_term)
    if beta:
        rate=1./(1.+beta*np.maximum(0.,(z-T)/(1.-T)))
        dz=dz*rate
        nf=f+heps*(z-f)*rate
    else:
        nf=f+heps*(z-f)
    if fatigue_scale is not None or capacity_fatigue_scale is not None:
        increment=heps*(z-f)*(rate if beta else 1.)
        comb_scale=(fatigue_scale if capacity_fatigue_scale is None else
                    (capacity_fatigue_scale if fatigue_scale is None else fatigue_scale*capacity_fatigue_scale))
        nf=f+np.where(increment>0,increment*comb_scale,increment)
    selected_count=0
    if hot_slow is not None:
        selected=hot_slow & (increment>0)
        nf[selected]=f[selected]+(increment[selected]*comb_scale[selected])*hot_multiplier
        selected_count=int(np.count_nonzero(selected))
    if rule == 'retain':
        nf=np.maximum(f,nf)
    elif rule == 'accumulate':
        nf=f+heps*z*(1-f)*(rate if beta else 1.)
    nz=z+h*dz
    if not np.all(np.isfinite(nz)) or not np.all(np.isfinite(nf)) or np.any(nz < -1e-12) or np.any(nz>1+1e-12) or np.any(nf < -1e-12) or np.any(nf>1+1e-12):
        raise ValueError('local reaction left invariant domain')
    return nz,nf,selected_count

class LocalExcitableSimulation(RuleSimulation):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.local_rate_beta=float(self.controller.config["fixed"].get("local_rate_beta",0.))
        if not np.isfinite(self.local_rate_beta) or self.local_rate_beta<0:
            raise ValueError("local_rate_beta must be finite and nonnegative")
        self.fatigue_rule=self.controller.config["fixed"].get("fatigue_rule", "recovering")
        if self.fatigue_rule not in ("recovering", "retain", "accumulate"):
            raise ValueError("unknown fatigue_rule")
        self.fatigue_affinity_normalization=self.controller.config['fixed'].get('coffee_fatigue_affinity_normalization',False)
        if not isinstance(self.fatigue_affinity_normalization,bool):raise ValueError('fatigue normalization must be boolean')
        if self.good=='coffee' and self.fatigue_affinity_normalization and self.fatigue_rule!='retain':raise ValueError('coffee fatigue normalization requires retained fatigue')
        self.coffee_hot_fatigue_multiplier=float(self.controller.config['fixed'].get('coffee_hot_fatigue_multiplier',1.)) if self.good=='coffee' else 1.
        if not np.isfinite(self.coffee_hot_fatigue_multiplier) or not 0<self.coffee_hot_fatigue_multiplier<=1:raise ValueError('hot fatigue multiplier must be in(0,1]')
        if self.coffee_hot_fatigue_multiplier!=1 and not (self.fatigue_affinity_normalization and self.coffee_any_hot_adjacency):raise ValueError('hot fatigue phase requires normalized coffee and monthly sender snapshot')
        fixed_cfg = self.controller.config["fixed"]
        self.preemption_mode = fixed_cfg.get("preemption_mode", "legacy")
        if self.preemption_mode not in PREEMPTION_MODES:
            raise ValueError("unknown preemption_mode: " + str(self.preemption_mode))
        if self.preemption_mode == "capacity_ceiling":
            self.preemption_k_min = float(fixed_cfg["preemption_k_min"])
            self.preemption_b_mid = float(fixed_cfg["preemption_b_mid"])
            self.preemption_power = float(fixed_cfg["preemption_power"])
            self.preemption_subthreshold_cap = float(fixed_cfg["preemption_subthreshold_cap"])
            self.capacity_fatigue_floor = float(fixed_cfg["capacity_fatigue_floor"])
            if not (np.isfinite(self.preemption_k_min) and 0.2 <= self.preemption_k_min < 0.45):
                raise ValueError("preemption_k_min must be in [0.2, 0.45)")
            if not (np.isfinite(self.preemption_b_mid) and self.preemption_b_mid > 0.):
                raise ValueError("preemption_b_mid must be positive")
            if not (np.isfinite(self.preemption_power) and self.preemption_power >= 1.):
                raise ValueError("preemption_power must be >= 1")
            if not (np.isfinite(self.preemption_subthreshold_cap) and self.preemption_subthreshold_cap >= 0.):
                raise ValueError("preemption_subthreshold_cap must be >= 0")
            if not (np.isfinite(self.capacity_fatigue_floor) and 0. < self.capacity_fatigue_floor <= 1.):
                raise ValueError("capacity_fatigue_floor must be in (0, 1]")
        elif self.preemption_mode == "capacity_hysteresis":
            self.preemption_k_min = self.controller.preemption_k_min
            self.preemption_b_mid = self.controller.preemption_b_mid
            self.preemption_power = self.controller.preemption_power
            self.capacity_fatigue_floor = self.controller.capacity_fatigue_floor
        self.clock=False
        self.x=np.asarray(self.x,dtype=float)
        self.fatigue=np.zeros(self.n)
        self.fatigue_frames=[]
        self.reaction_last_month=None
        self.reaction_month_U=0
        self.reaction_total_U=0
        self.reaction_passes=0
        if self.market_tradition:self.initialize_origin_state()

    def local_terms(self,v,p,retention,old=None):
        p,_,internal=super().local_terms(v,p,retention,old)
        return p,1.,internal

    def _clocks(self,t):
        return

    def local_reaction(self):
        if self.reaction_last_month==self.t:
            raise RuntimeError('reaction invoked twice in one calendar month')
        self.reaction_last_month=self.t
        self.reaction_passes+=1
        start=self.U
        self.U+=7*self.n
        active=((self.x>0)|(self.fatigue>0)) if self.fatigue_rule == "recovering" else (self.x>0)
        ids=np.flatnonzero(active & ~self.zone_mask)
        if self.owned_transmission():
            ids = ids[self.controller.state.owner[ids] >= 0]
        if len(ids):
            state=self.controller.state;cfg=self.controller.config
            profile=cfg['profiles'][self.good]
            affinity=np.fromiter((profile.get('affinity',1.)*profile.get('religion_group',{}).get(state.religion_group[v],1.)*profile.get('culture',{}).get(state.culture[v],1.) for v in ids),float)
            preemption_mode = getattr(self, 'preemption_mode', 'legacy')
            hysteresis = preemption_mode == 'capacity_hysteresis'
            country_cap = preemption_mode == COUNTRY_CAP_MODE
            country_barrier = (country_cap and self.good in ('coffee', 'tea')
                               and 'preemption' not in self.controller.disabled_rules)
            if country_cap:
                b_sub = np.zeros(len(ids))
            elif hysteresis and self.good in ('coffee', 'tea'):
                barrier, b_sub = np.fromiter(
                    (self.controller._preemption_pair(self.good, int(v)) for v in ids),
                    dtype=np.dtype((float, 2)), count=len(ids),
                ).T
            else:
                barrier=np.fromiter((self.controller.preemption_load(self.good,int(v)) for v in ids),float)
                b_sub = barrier
            multip=np.fromiter((self.controller.multiplier(self.good,int(state.owner[v]),self.t) for v in ids),float)
            ban=np.fromiter((max((e.get('decay_scale',1.) for e in self.controller.effects.get((self.good,int(state.owner[v])),()) if e.get('policy')=='P3'),default=1.) for v in ids),float)
            self.U+=16*len(ids)
            z=self.x[ids]/100.;f=self.fatigue[ids].copy();old=self.x[ids].copy()
            h=cfg['fixed']['local_excitable_h'];steps=round(1/h)
            if abs(steps*h-1)>1e-9:raise ValueError('substeps must cover exactly one month')
            T=cfg['fixed']['local_excitable_T'];eps=cfg['fixed']['local_excitable_eps']
            if country_cap:
                capacity = cap_f_scale = None
                if country_barrier:
                    ctl = self.controller
                    owners = state.owner[ids]
                    owned = owners >= 0
                    for i in np.flatnonzero(owned):
                        b_sub[i] = ctl._wine_preemption(int(ids[i])) + ctl.country_active_sub[self.good][owners[i]]
                    np.minimum(b_sub, self.preemption_subthreshold_cap, out=b_sub)
                    caps = np.ones(len(ids))
                    caps[owned] = ctl.country_cap[self.good][owners[owned]]
                    if np.any(caps < 1.):
                        capacity = caps
                        cap_f_scale = np.ones(len(ids))
                        cap_f_scale[owned] = ctl.country_f_scale[self.good][owners[owned]]
                        self.U += 2 * len(ids)
                A = affinity * multip / (1. + b_sub) if country_barrier else affinity * multip
                use_cap_substep = capacity is not None
            elif preemption_mode in ('capacity_ceiling', 'capacity_hysteresis') and np.any(barrier > self.preemption_subthreshold_cap):
                b_cap = self.preemption_subthreshold_cap
                if not hysteresis:
                    b_sub = np.minimum(barrier, b_cap)
                A = affinity * multip / (1. + b_sub)
                eff_b = np.maximum(0., barrier - b_cap)
                k_min, b_mid, pwr = self.preemption_k_min, self.preemption_b_mid, self.preemption_power
                capacity = np.where(eff_b <= 0., 1., k_min + (1. - k_min) / (1. + (eff_b / b_mid) ** pwr))
                prog_k = np.clip((capacity - 0.42) / (0.80 - 0.42), 0., 1.)
                cap_f_scale = self.capacity_fatigue_floor + (1. - self.capacity_fatigue_floor) * prog_k * prog_k * (3. - 2. * prog_k)
                self.U += 14 * len(ids)
                use_cap_substep = True
            elif hysteresis:
                A = affinity * multip / (1. + b_sub)
                capacity = None
                cap_f_scale = None
                use_cap_substep = False
            else:
                b_sub = barrier
                A=affinity*multip/(1+barrier)
                capacity = None
                cap_f_scale = None
                use_cap_substep = False
            # Keep the archived substep count/order at s=1; advance s internal
            # months each calendar month, scaling excitation AND fatigue together.
            endogenous_scale = getattr(self, 'endogenous_time_scale', 1.)
            if endogenous_scale != 1.:h *= endogenous_scale;self.U+=1
            heps=h*eps;self.U+=1
            normalize=self.good=='coffee' and getattr(self,'fatigue_affinity_normalization',False)
            if normalize:
                # Static religion prior only: excludes culture, policy and competition.
                fatigue_scale=np.fromiter((profile.get('religion_group',{}).get(state.religion_group[v],1.)/2. for v in ids),float)
                if np.any(~np.isfinite(fatigue_scale)) or np.any(fatigue_scale<=0):raise ValueError('invalid coffee fatigue scale')
                self.U+=3*len(ids)
            hot_multiplier=getattr(self,'coffee_hot_fatigue_multiplier',1.) if self.good=='coffee' else 1.
            hot_slow=None
            if hot_multiplier!=1:
                if self.sender_snapshot_month!=self.t:raise RuntimeError('Missing own hot-phase snapshot')
                hot_slow=self.sender_snapshot[ids] & (fatigue_scale<1.)
                self.U+=3*len(ids)
            extra_substep = (dict(capacity=capacity, subthreshold_only_barrier=hysteresis or country_barrier,
                                  capacity_fatigue_scale=cap_f_scale)
                             if use_cap_substep or country_barrier else {})
            for _ in range(steps):
                z,f,selected_count=excitable_substep(z,f,h=h,heps=heps,T=T,A=A,ban=ban,
                    barrier=b_sub,beta=self.local_rate_beta,
                    fatigue_scale=fatigue_scale if normalize else None,hot_slow=hot_slow,
                    hot_multiplier=hot_multiplier,rule=self.fatigue_rule,**extra_substep)
                if self.local_rate_beta:self.U+=8*len(ids)+1
                if normalize:self.U+=7*len(ids)
                if hot_slow is not None:self.U+=2*len(ids)+4*selected_count
                if use_cap_substep:self.U+=8*len(ids)
                self.U+=31*len(ids)
            new=z*100.;new[new<self.P.eps]=0
            if self.fatigue_rule == "recovering":
                f[(new==0)&(f<self.P.eps/100.)]=0
            self.x[ids]=new;self.fatigue[ids]=f
            self.U+=6*len(ids)
            if hysteresis:
                self.ever_stage3[ids[new >= self.controller.habit_stage3_threshold]] = True
                self.U += 2 * len(ids)
            crossed=(old<=0)&(new>0)
            for threshold in (1,20,45,70,100):crossed|=(old<threshold)&(new>=threshold)
            for index in np.flatnonzero(crossed):
                v=int(ids[index]);self.direct_kind='local';self.direct_evidence=set(self.fact_ancestry.get(v,()))
                self._note(v,float(new[index]),self.t);self.direct_kind=None;self.direct_evidence=set();self.U+=2
            for index in np.flatnonzero(new>0):
                v=int(ids[index]);self.U+=self._push(v)
                for u in self.g.outgoing[v]:self.U+=1+self._push(u)
        self.reaction_month_U=self.U-start
        self.reaction_total_U+=self.reaction_month_U

    def begin_month(self):
        if self.done or self.t>=self.P.max_months:return False
        self.month_start_U=self.U
        self.internal_logged.clear();self.arrivals_this_month.clear()
        self.snapshot_any_hot_senders()
        self.snapshot_market_strength()
        self.controller.prepare_good(self);self.refresh_aggregates()
        self.local_reaction()
        return True

    def _finish_month(self,*args):
        t=self.t
        super()._finish_month(*args)
        if self.P.frames_every and t%self.P.frames_every==0:
            values=np.rint(np.clip(self.fatigue,0,1)*255).astype(np.uint8)
            values[self.zone_mask]=0
            self.fatigue_frames.append({'month':t,'values_b64':base64.b64encode(values.tobytes()).decode('ascii')})

    def fatigue_payload(self):
        rows=[dict(row) for row in self.fatigue_frames]
        if self.frames and (not rows or rows[-1]['month']!=self.frames[-1][0]):
            values=np.rint(np.clip(self.fatigue,0,1)*255).astype(np.uint8)
            values[self.zone_mask]=0
            rows.append({'month':self.frames[-1][0],'values_b64':base64.b64encode(values.tobytes()).decode('ascii')})
        return rows
