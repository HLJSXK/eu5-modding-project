"""Post-run signed-market diagnostics. No simulation or scheduling is performed."""
from pathlib import Path
import base64,gzip,json
import numpy as np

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
    before=max(0,onset-1);cohort=(x[before]>=20)&eligible[onset];exits=[];censored=0;lost=0
    for j in np.flatnonzero(cohort):
        for t in range(onset,len(x)):
            if not eligible[t,j]:lost+=1;break
            if x[t,j]<20:exits.append(t-onset);break
        else:censored+=1
    after={}
    for lag in (12,60,120):
        t=onset+lag
        after[str(lag)]=(dict(hot_remaining=int(np.count_nonzero(cohort&eligible[t]&(x[t]>=20))),eligible_remaining=int(np.count_nonzero(cohort&eligible[t])),original_cohort=int(cohort.sum())) if t<len(x) else None)
    return dict(onset_month=onset,definition='Locations hot just before the negative-output month, eligible at that month; first exit may have lag0',hot_cohort=int(cohort.sum()),first_exit_lag_months=spread(exits),exit_right_censored=censored,exit_lost_eligibility=lost,private_f_before_cooling=spread(f[before,cohort]),cohort_followup=after)

def synchronization(run,old):
    states=np.load(run/'market_state_monthly.npz');smeta=read(run/'market_state_metadata.json')
    loc=np.load(run/'market_sync_monthly.npz');meta=read(run/'market_sync_metadata.json')
    prior_states=np.load(old/'market_state_monthly.npz')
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
        summary=dict(market_id=row['market_id'],cohort_locations=len(nodes),denominator_min=int(denom.min()),denominator_max=int(denom.max()),membership_changes=row['membership_changes'],current_market_coverage_exact=not row['membership_changes'],market_peak=float(mx.max()),market_first20=start,old_market_first20=int(np.flatnonzero(prior_states['coffee_x'][:,market]>=20)[0]) if np.any(prior_states['coffee_x'][:,market]>=20) else None,old_market_peak=float(prior_states['coffee_x'][:,market].max()),peak_simultaneous_hot_fraction=float(fractions.max()),peak_month=int(np.argmax(fractions)),ever_hot_locations=int(np.any(hot,axis=0).sum()),annual_pair=dict(months=months.tolist(),current_hot_fraction=new_annual,dynamic_hot_fraction=old_annual,current_peak=float(max(new_annual)),dynamic_peak=float(max(old_annual)),old_denominator_min=min(old_denoms),old_denominator_max=max(old_denoms)),phase_groups=None)
        anynegative=np.flatnonzero(states['coffee_I'][:,market]<0);firstnegative=int(anynegative[0]) if len(anynegative) else None
        summary['first_negative_any_month']=firstnegative;summary['negative_onset_any']=cooling_onset(x,f,eligible,firstnegative)
        summary['annual_timing']=dict(candidate=annual_timing(hot[months],eligible[months],months),dynamic=annual_timing(np.array(old_hot_rows),np.array(old_valid_rows),months))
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
            summary['phase_groups']=dict(market_peak_month=market_peak,location_coverage_peak_month=peak,location_minus_market_peak_months=peak-market_peak,first_negative_output_after_market_peak=negative_start,start_month=start,end_exclusive=stop,right_censored=stop==6000,groups=details,phase_peak_month=peak,peak_hot_cohort=int(cohort.sum()),first_exit_after_peak_months=spread(exits),exit_right_censored=censored,exit_lost_eligibility=lost,private_f_at_phase_peak=spread(f[peak,cohort]))
        result['regions'][label]=summary
    return result

def plot_synchrony(run,old,summary,destination):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    states=np.load(run/'market_state_monthly.npz');prior=np.load(old/'market_state_monthly.npz');meta=read(run/'market_state_metadata.json');loc=np.load(run/'market_sync_monthly.npz')
    years=1337+states['months']/12
    fig,axes=plt.subplots(3,3,figsize=(16,10),layout='constrained')
    for rowaxes,(city,row) in zip(axes,summary['regions'].items()):
        m=meta['market_names'].index(row['market_id']);left,middle,right=rowaxes
        left.plot(years,states['coffee_x'][:,m],color='#146a90',lw=1,label='Signed candidate market x')
        left.plot(years,prior['coffee_x'][:,m],color='#8c9498',ls='--',lw=1,label='Previous dynamic market x')
        left.set_ylim(0,102);left.set_ylabel('Market x');out=left.twinx();out.plot(years,states['coffee_I'][:,m],color='#c66a2b',lw=.8,label='Signed I');out.axhline(0,color='#c66a2b',lw=.5);out.set_ylabel('I / normal service')
        left.set_title(city+' / market phase and output',loc='left',fontsize=10);left.legend(fontsize=7,loc='upper left')
        phase=row['phase_groups'];start=max(0,(phase['start_month']-120) if phase else row['peak_month']-120);stop=min(6000,(phase['end_exclusive']+240) if phase else row['peak_month']+360)
        x=loc[city+'_x'];valid=loc[city+'_eligible'].astype(bool)
        for j in range(x.shape[1]):middle.plot(years[start:stop],np.where(valid[start:stop,j],x[start:stop,j],np.nan),color='#417f69',alpha=.16,lw=.65)
        middle.set_ylim(0,102);middle.set_ylabel('Real monthly location x');middle.set_title(city+' / actual monthly roster, including still-cold',loc='left',fontsize=10)
        if phase:
            for t in [phase['start_month'],phase['end_exclusive']-1]:middle.axvline(1337+t/12,color='#b0793e',ls=':',lw=.8)
            middle.axvline(1337+phase['market_peak_month']/12,color='#146a90',ls='--',lw=.8)
            if phase['first_negative_output_after_market_peak'] is not None:middle.axvline(1337+phase['first_negative_output_after_market_peak']/12,color='#b44340',ls='--',lw=.8)
        pair=row['annual_pair'];annual=1337+np.asarray(pair['months'])/12
        right.plot(annual,pair['current_hot_fraction'],color='#176a93',marker='.',ms=2,lw=1,label='Candidate observed annually')
        right.plot(annual,pair['dynamic_hot_fraction'],color='#9b6b52',marker='.',ms=2,lw=1,ls='--',label='Previous dynamic annual observations')
        right.set_ylim(0,1.02);right.set_ylabel('Eligible locations x>=20 / count');right.set_title(city+' / fair paired annual hot coverage',loc='left',fontsize=10);right.legend(fontsize=7,loc='upper left')
        for ax in rowaxes:ax.grid(alpha=.15);ax.set_xlabel('Simulation year')
    fig.suptitle('Signed market pulse / actual monthly cohorts and annual-only scientific comparison',fontsize=13)
    fig.savefig(destination,dpi=160);plt.close(fig)
