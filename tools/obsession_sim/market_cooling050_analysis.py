"""Post-run signed-market diagnostics. No simulation or scheduling is performed."""
from pathlib import Path
import base64,gzip,json
import numpy as np

def _npz(path):
    with np.load(path) as archive:return {key:archive[key] for key in archive.files}

def read(path):return json.loads(path.read_text(encoding='utf-8'))
def spread(values):
    a=np.asarray(values,dtype=float)
    if not len(a):return dict(observed=0,p10=None,p50=None,p90=None,p10_p90_width=None,iqr=None)
    q=np.quantile(a,[.1,.25,.5,.75,.9])
    return dict(observed=len(a),p10=float(q[0]),p50=float(q[2]),p90=float(q[4]),p10_p90_width=float(q[4]-q[0]),iqr=float(q[3]-q[1]))

def annual_timing(hot,valid,months):
    reached=[];never=0
    for j in np.flatnonzero(np.any(valid,axis=0)):
        hits=np.flatnonzero(hot[:,j])
        if len(hits):reached.append(int(months[hits[0]]))
        else:never+=1
    denom=valid.sum(axis=1);fractions=np.divide(hot.sum(axis=1),denom,out=np.zeros(len(months)),where=denom>0);peak=int(np.argmax(fractions));cohort=hot[peak];exits=[];censored=0;lost=0
    for j in np.flatnonzero(cohort):
        for k in range(peak+1,len(months)):
            if not valid[k,j]:lost+=1;break
            if not hot[k,j]:exits.append(int(months[k]-months[peak]));break
        else:censored+=1
    return dict(precision='Annual observed first-hot/first-exit, not exact monthly events; cooling/reheating between frames may be missed',ever_eligible=int(np.any(valid,axis=0).sum()),never_observed_hot=never,first_observed20_absolute_months=spread(reached),coverage_peak_month=int(months[peak]),peak_hot_cohort=int(cohort.sum()),first_observed_exit_lag_months=spread(exits),exit_right_censored=censored,exit_lost_eligibility=lost)

def cooling_onset(x,f,eligible,onset):
    if onset is None:return None
    before=max(0,onset-1);cohort=(x[before]>=20)&eligible[onset];exits=[];censored=0;lost=0;reheats=[];reheat120=0;reheat240=0;exit120=0;after={};reheat_censored=0;reheat_lost=0
    for j in np.flatnonzero(cohort):
        first_exit=None
        for t in range(onset,len(x)):
            if not eligible[t,j]:lost+=1;break
            if x[t,j]<20:first_exit=t;exits.append(t-onset);break
        else:censored+=1
        if first_exit is not None:
            exit120+=first_exit-onset<=120
            for t in range(first_exit+1,len(x)):
                if not eligible[t,j]:reheat_lost+=1;break
                if x[t,j]>=20:
                    reheats.append(t-onset);reheat120+=t-onset<=120;reheat240+=t-onset<=240;break
            else:reheat_censored+=1
    for lag in (12,60,120,240,600):
        t=onset+lag
        after[str(lag)]=(dict(hot_remaining=int(np.count_nonzero(cohort&eligible[t]&(x[t]>=20))),eligible_remaining=int(np.count_nonzero(cohort&eligible[t])),original_cohort=int(cohort.sum()),whole_roster_hot=int(np.count_nonzero(eligible[t]&(x[t]>=20))),whole_roster_eligible=int(np.count_nonzero(eligible[t]))) if t<len(x) else None)
    return dict(onset_month=onset,definition='Monthly endpoint locations hot immediately before negative-output month and eligible at onset; lag0 permitted; later reheat is counted separately',hot_cohort=int(cohort.sum()),first_exit_lag_months=spread(exits),exit_right_censored=censored,exit_lost_eligibility=lost,private_f_before_cooling=spread(f[before,cohort]),exited_within120=int(exit120),observed_reheated_after_exit=len(reheats),reheat_right_censored=reheat_censored,reheat_lost_eligibility=reheat_lost,reheated_within120=int(reheat120),reheated_within240=int(reheat240),first_reheat_lag_months=spread(reheats),cohort_followup=after)

def monthly_episode(mx,I,x,f,eligible):
    hits=np.flatnonzero(mx>=20)
    if not len(hits):return dict(market_first20=None,negative_onset_after_market_peak=None,scope='No market20 episode; not judged as successful cooling')
    start=int(hits[0]);stop=start
    while stop<len(mx) and mx[stop]>=20:stop+=1
    peak=start+int(np.argmax(mx[start:stop]));neg=np.flatnonzero(I[peak+1:]<0);onset=peak+1+int(neg[0]) if len(neg) else None
    return dict(market_first20=start,market_first_episode_end=stop,market_peak_month=peak,negative_onset_after_market_peak=cooling_onset(x,f,eligible,onset))

def synchronization(run,old):
    states=_npz(run/'market_state_monthly.npz');smeta=read(run/'market_state_metadata.json')
    loc=_npz(run/'market_sync_monthly.npz');meta=read(run/'market_sync_metadata.json')
    prior_states=_npz(old/'market_state_monthly.npz');prior_loc=_npz(old/'market_sync_monthly.npz');prior_meta=read(old/'market_sync_metadata.json')
    prior=json.loads(gzip.decompress((old/'annual_coffee.json.gz').read_bytes()))
    months=np.asarray([r['month'] for r in prior['frames']],dtype=int)
    assert np.array_equal(loc['months'],np.arange(6000))
    result=dict(scope='Coffee; fixed1337 noncustom market roster, current eligibility denominator; no interpolation of old annual observations',regions={})
    for label,row in meta['regions'].items():
        nodes=np.asarray(row['nodes'],dtype=int);x=loc[label+'_x'];f=loc[label+'_f'];eligible=loc[label+'_eligible'].astype(bool)
        assert x.shape==f.shape==eligible.shape==(6000,len(nodes))
        assert np.all(np.isfinite(x)) and np.all((x>=0)&(x<=100))
        market=smeta['market_names'].index(row['market_id']);mx=states['coffee_x'][:,market]
        hot=(x>=20)&eligible;denom=eligible.sum(axis=1);fractions=np.divide(hot.sum(axis=1),denom,out=np.zeros(6000),where=denom>0)
        new_annual=[];old_annual=[];old_denoms=[];old_hot_rows=[];old_valid_rows=[]
        for i,t in enumerate(months):
            owner=np.frombuffer(base64.b64decode(prior['owner_frames'][i]['values_b64']),dtype='<i4')[nodes]
            valid=(owner>=0)&~np.isin(nodes,prior['custom_nodes'])
            stage=np.frombuffer(prior['frames'][i]['stages'].encode(),dtype=np.uint8)[nodes]
            oldhot=(stage>=ord('d'))&valid # Unquantized engine stage, not uint16 threshold bins.
            old_hot_rows.append(oldhot);old_valid_rows.append(valid);old_denoms.append(int(valid.sum()))
            old_annual.append(float(oldhot.sum()/valid.sum()) if valid.any() else 0.)
            new_annual.append(float(fractions[t]))
        hits=np.flatnonzero(mx>=20);start=int(hits[0]) if len(hits) else None
        summary=dict(market_id=row['market_id'],cohort_locations=len(nodes),denominator_min=int(denom.min()),denominator_max=int(denom.max()),membership_changes=row['membership_changes'],current_market_coverage_exact=not row['membership_changes'],market_peak=float(mx.max()),market_first20=start,old_market_first20=int(np.flatnonzero(prior_states['coffee_x'][:,market]>=20)[0]) if np.any(prior_states['coffee_x'][:,market]>=20) else None,old_market_peak=float(prior_states['coffee_x'][:,market].max()),peak_simultaneous_hot_fraction=float(fractions.max()),peak_month=int(np.argmax(fractions)),ever_hot_locations=int(np.any(hot,axis=0).sum()),annual_pair=dict(months=months.tolist(),current_hot_fraction=new_annual,late_hot_fraction=old_annual,current_peak=float(max(new_annual)),late_peak=float(max(old_annual)),old_denominator_min=min(old_denoms),old_denominator_max=max(old_denoms)),phase_groups=None)
        anynegative=np.flatnonzero(states['coffee_I'][:,market]<0);firstnegative=int(anynegative[0]) if len(anynegative) else None
        summary['first_negative_any_month']=firstnegative;summary['negative_onset_any']=cooling_onset(x,f,eligible,firstnegative)
        oldrow=prior_meta['regions'][label];assert oldrow['nodes']==row['nodes']
        ox=prior_loc[label+'_x'];of=prior_loc[label+'_f'];oe=prior_loc[label+'_eligible'].astype(bool)
        assert ox.shape==of.shape==oe.shape==x.shape
        old_hot=(ox>=20)&oe;old_denom=oe.sum(axis=1);old_fraction=np.divide(old_hot.sum(axis=1),old_denom,out=np.zeros(6000),where=old_denom>0)
        summary['global_market_peak_month']=int(np.argmax(mx))
        summary['monthly_pair']=dict(candidate_peak=float(fractions.max()),late_peak=float(old_fraction.max()),months=list(range(6000)),candidate_hot_fraction=fractions.tolist(),late_hot_fraction=old_fraction.tolist(),candidate_timing=annual_timing(hot,eligible,np.arange(6000)),late_timing=annual_timing(old_hot,oe,np.arange(6000)),late_episode=monthly_episode(prior_states['coffee_x'][:,market],prior_states['coffee_I'][:,market],ox,of,oe))
        for key in ('candidate_timing','late_timing'):summary['monthly_pair'][key]['precision']='Actual monthly endpoint first20/exit; directly paired same fixed cohort and grid, not annual interpolation'
        summary['annual_timing']=dict(candidate=annual_timing(hot[months],eligible[months],months),late=annual_timing(np.array(old_hot_rows),np.array(old_valid_rows),months))
        if start is not None:
            stop=start
            while stop<6000 and mx[stop]>=20:stop+=1
            before=x[start-1] if start else np.zeros(len(nodes))
            ever_before=np.any(hot[:start],axis=0) if start else np.zeros(len(nodes),dtype=bool)
            valid_start=eligible[start]
            groups=dict(A_already_hot=valid_start&(before>=20),B_cold_previously_hot=valid_start&(before<20)&ever_before,C_never_hot=valid_start&~ever_before&(before<20))
            details={}
            for key,mask in groups.items():
                lag=[];unreached=[]
                if key!='A_already_hot':
                    for j in np.flatnonzero(mask):
                        idx=np.flatnonzero(hot[start:stop,j])
                        if len(idx):lag.append(int(idx[0]))
                        else:unreached.append(row['names'][j])
                details[key]=dict(eligible=int(mask.sum()),reached_in_first_market_episode=len(lag) if key!='A_already_hot' else None,unreached_at_episode_end=len(unreached) if key!='A_already_hot' else None,unreached_names=unreached,first20_lag_months=spread(lag) if key!='A_already_hot' else None,interpretation='Already-hot locations are never counted as synchronized new ignition' if key=='A_already_hot' else 'Lag statistics only among reached; unreached denominator retained explicitly')
            peak=start+int(np.argmax(fractions[start:stop]));cohort=hot[peak];exits=[];censored=0;lost=0
            for j in np.flatnonzero(cohort):
                exit_time=None
                for t in range(peak+1,6000):
                    if not eligible[t,j]:lost+=1;break
                    if x[t,j]<20:exit_time=t-peak;break
                else:censored+=1
                if exit_time is not None:exits.append(exit_time)
            positive=np.flatnonzero(states['coffee_I'][:,market]>0);rise=start
            while rise>0 and states['coffee_I'][rise-1,market]>0:rise-=1
            summary['first_positive_output_month']=int(positive[0]) if len(positive) else None
            summary['positive_run_start_containing_first20']=rise
            summary['phase_anchor_note']='First market x>=20, not first signal: positive I may already have contributed before this anchor. A is pre20-hot, not non-market-caused; C means never local-hot, not never contacted.'
            market_peak=start+int(np.argmax(mx[start:stop]));negative=np.flatnonzero(states['coffee_I'][market_peak+1:,market]<0)
            negative_start=market_peak+1+int(negative[0]) if len(negative) else None
            summary['negative_onset_after_market_peak']=cooling_onset(x,f,eligible,negative_start)
            summary['phase_groups']=dict(first_episode_is_global_peak=market_peak==int(np.argmax(mx)),market_peak_month=market_peak,location_coverage_peak_month=peak,location_minus_market_peak_months=peak-market_peak,first_negative_output_after_market_peak=negative_start,start_month=start,end_exclusive=stop,right_censored=stop==6000,groups=details,phase_peak_month=peak,peak_hot_cohort=int(cohort.sum()),first_exit_after_peak_months=spread(exits),exit_right_censored=censored,exit_lost_eligibility=lost,private_f_at_phase_peak=spread(f[peak,cohort]))
        result['regions'][label]=summary
    return result

def plot_synchrony(run,old,summary,destination):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    states=_npz(run/'market_state_monthly.npz');prior=_npz(old/'market_state_monthly.npz');meta=read(run/'market_state_metadata.json');loc=_npz(run/'market_sync_monthly.npz')
    years=1337+states['months']/12
    fig,axes=plt.subplots(3,3,figsize=(16,10),layout='constrained')
    for rowaxes,(city,row) in zip(axes,summary['regions'].items()):
        m=meta['market_names'].index(row['market_id']);left,middle,right=rowaxes
        left.plot(years,states['coffee_x'][:,m],color='#146a90',lw=1,label='Calibration market x')
        left.plot(years,prior['coffee_x'][:,m],color='#8c9498',ls='--',lw=1,label='Correct790b parent c=1 (T=.06) market x')
        left.set_ylim(0,102);left.set_ylabel('Market x');out=left.twinx();line_I,=out.plot(years,states['coffee_I'][:,m],color='#c66a2b',lw=.8,label='Signed I');out.axhline(0,color='#c66a2b',lw=.5);out.set_ylabel('I / normal service')
        left.set_title(city+' / market phase and output',loc='left',fontsize=10);handles,labels=left.get_legend_handles_labels();left.legend(handles+[line_I],labels+['Calibration signed I'],fontsize=7,loc='upper left')
        phase=row['phase_groups'];start=max(0,(phase['start_month']-120) if phase else row['peak_month']-120);stop=min(6000,(phase['end_exclusive']+240) if phase else row['peak_month']+360)
        x=loc[city+'_x'];valid=loc[city+'_eligible'].astype(bool)
        for j in range(x.shape[1]):middle.plot(years[start:stop],np.where(valid[start:stop,j],x[start:stop,j],np.nan),color='#417f69',alpha=.16,lw=.65)
        middle.set_ylim(0,102);middle.set_ylabel('Real monthly location x');middle.set_title(city+' / actual monthly roster, including still-cold',loc='left',fontsize=10)
        if phase:
            for t in [phase['start_month'],phase['end_exclusive']-1]:middle.axvline(1337+t/12,color='#b0793e',ls=':',lw=.8)
            middle.axvline(1337+phase['market_peak_month']/12,color='#146a90',ls='--',lw=.8)
            if phase['first_negative_output_after_market_peak'] is not None:middle.axvline(1337+phase['first_negative_output_after_market_peak']/12,color='#b44340',ls='--',lw=.8)
        pair=row['monthly_pair'];annual=1337+np.asarray(pair['months'])/12
        right.plot(annual,pair['candidate_hot_fraction'],color='#176a93',lw=1,label='Calibration actual monthly')
        right.plot(annual,pair['late_hot_fraction'],color='#9b6b52',lw=1,ls='--',label='Correct790b parent c=1 (T=.06) actual monthly')
        right.set_ylim(0,1.02);right.set_ylabel('Eligible locations x>=20 / count');right.set_title(city+' / paired actual monthly hot coverage',loc='left',fontsize=10);right.legend(fontsize=7,loc='upper left')
        for ax in rowaxes:ax.grid(alpha=.15);ax.set_xlabel('Simulation year')
    fig.suptitle('Natural-negative cooling c=.5 / actual monthly cohorts vs correct790b c=1',fontsize=13)
    fig.savefig(destination,dpi=160);plt.close(fig)


def response_one(run):
    a=_npz(run/'market_state_monthly.npz');meta=read(run/'market_state_metadata.json');cfg=read(run/'run_started.json')['config'];T=cfg['fixed']['local_excitable_T'];c=cfg['fixed'].get('market_natural_cooling_scale',1.);out={}
    def first(v):
        hits=np.flatnonzero(v);return int(hits[0]) if len(hits) else None
    for good in ('coffee','tea','tobacco'):
        N=a[good+'_N'];x=a[good+'_x'];f=a[good+'_f'];details=[];pre=np.ones_like(N,dtype=bool)
        for j,mid in enumerate(meta['market_names']):
            n={str(k):first(N[:,j]>=k) for k in (1,5,10)};m={str(k):first(x[:,j]>=k) for k in (6,20)}
            if m['20'] is not None:pre[m['20']:,j]=False
            details.append(dict(market_id=mid,N_max=int(N[:,j].max()),first_N=n,first_M=m,N_at_first_M6=int(N[m['6'],j]) if m['6'] is not None else None,N_at_first_M20=int(N[m['20'],j]) if m['20'] is not None else None,max_N_through_first_M20=int(N[:m['20']+1,j].max()) if m['20'] is not None else None,f_at_M20=float(f[m['20'],j]) if m['20'] is not None else None,N_after_first_M20={str(lag):dict(month=m['20']+lag,N=int(N[m['20']+lag,j]),delta_from_onset=int(N[m['20']+lag,j]-N[m['20'],j])) if m['20'] is not None and m['20']+lag<6000 else None for lag in (60,120)}))
        response_N={}
        for lag in (60,120):
            observed=[r['N_after_first_M20'][str(lag)] for r in details if r['N_after_first_M20'][str(lag)] is not None]
            response_N[str(lag)]=dict(eligible_windows=len(observed),M20_without_enough_followup=sum(r['first_M']['20'] is not None and r['N_after_first_M20'][str(lag)] is None for r in details),N_change=spread([r['delta_from_onset'] for r in observed]),N_increased=sum(r['delta_from_onset']>0 for r in observed),N_unchanged=sum(r['delta_from_onset']==0 for r in observed),N_decreased=sum(r['delta_from_onset']<0 for r in observed))
        delays={} 
        for n in (1,5,10):
            for m in (6,20):
                nonnegative=[];early=[];censored=[];missing_anchor=[];neither=0
                for row in details:
                    tn=row['first_N'][str(n)];tm=row['first_M'][str(m)]
                    if tn is not None and tm is not None:
                        if tm>=tn:nonnegative.append(tm-tn)
                        else:early.append(row['market_id'])
                    elif tn is not None:censored.append(dict(market_id=row['market_id'],observed_months=5999-tn))
                    elif tm is not None:missing_anchor.append(row['market_id'])
                    else:neither+=1
                delays[f'N{n}_M{m}']=dict(nonnegative_observed=spread(nonnegative),market_before_count_anchor=early,count_anchor_never_but_market_reached=missing_anchor,count_reached_market_unreached_right_censored=censored,neither=neither)
        active=(N>0)&pre;common=active&(x>0)&(x<6);own=active&(x>0)&(x<100*T)
        out[good]=dict(T=T,natural_cooling_scale=c,ever_N_positive=int(np.any(N>0,axis=0).sum()),ever_M6=int(np.any(x>=6,axis=0).sum()),ever_M20=int(np.any(x>=20,axis=0).sum()),N_positive_never_M20=int(np.sum(np.any(N>0,axis=0)&~np.any(x>=20,axis=0))),pre20_active_months=int(active.sum()),common_low6_pre20_months=int(common.sum()),own_naturalT_pre20_months=int(own.sum()),common_low6_pre20_fraction=float(common.sum()/active.sum()) if active.sum() else None,anchor_delays=delays,N_followup_after_M20=response_N,markets=details)
    return out


def response_comparison(run,old):
    a=response_one(old);b=response_one(run);out={}
    for good in a:
        prior={r['market_id']:r for r in a[good]['markets']};newly=[r for r in b[good]['markets'] if r['first_M']['20'] is not None and prior[r['market_id']]['first_M']['20'] is None]
        lost=[r for r in b[good]['markets'] if r['first_M']['20'] is None and prior[r['market_id']]['first_M']['20'] is not None]
        out[good]=dict(previous=a[good],candidate=b[good],newly_reached_M20=newly,previously_reached_now_missing=lost)
    return dict(scope='Actual full-world monthly N/x/f, direct paired half parent; first market20 only, common absolute x6; natural T stays .06, only natural-negative g scale differs. Count anchors may follow market heating; negative lags excluded from response duration and listed explicitly. Censoring/missing kept. No historical-score selection and no identification of fixed-N causal effect.',goods=out)


def plot_response(data,destination):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained');goods=list(data['goods']);colors=['#8c9498','#216d93']
    for k,(role,label) in enumerate([('previous','Correct790b c=1, T=.06'),('candidate','Candidate c=.5, T=.06')]):
        rows=[data['goods'][g][role] for g in goods];pos=np.arange(3)+(k-.5)*.35
        axes[0].bar(pos,[r['ever_M20'] for r in rows],width=.35,color=colors[k],label=label)
        axes[1].bar(pos,[r['common_low6_pre20_fraction'] for r in rows],width=.35,color=colors[k],label=label)
    axes[0].set_ylabel('Markets ever xM>=20 (all 128 identities)');axes[0].set_ylim(0,128)
    axes[1].set_ylabel('Pre-first-M20 active months with 0<xM<6 / N>0 months');axes[1].set_ylim(0,1)
    for ax in axes:ax.set_xticks(np.arange(3),goods);ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2)
    fig.suptitle('Actual monthly world response / only natural-negative cooling changes / same T=.06 and low x6 scale')
    fig.savefig(destination,dpi=160);plt.close(fig)
