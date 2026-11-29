"""Actual full-run bridge chronology, with old annual points explicitly interval-censored."""
from pathlib import Path
import json,base64,gzip,hashlib
import numpy as np

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def arrays(p):
    with np.load(p) as a:return {key:a[key] for key in a.files}
def first(mask):return int(np.flatnonzero(mask)[0]) if np.any(mask) else None
def segments(mask):
    result=[];i=0
    while i<len(mask):
        if not mask[i]:i+=1;continue
        start=i
        while i<len(mask) and mask[i]:i+=1
        result.append(dict(start=start,end_exclusive=i,months=i-start,right_censored=i==len(mask)))
    return result

def summarize(run,old):
    d=arrays(run/'bridge_monthly.npz');meta=read(run/'bridge_metadata.json');states=arrays(run/'market_state_monthly.npz');sm=read(run/'market_state_metadata.json');prior_states=arrays(old/'market_state_monthly.npz')
    assert np.array_equal(d['months'],np.arange(6000));served=d['served'].astype(bool);end=np.where(served,d['x_post_serve'],d['x_post_reaction']);eligible=d['recipient_eligible'].astype(bool)
    assert end.shape==(6000,len(meta['names'])) and np.all(np.isfinite(end))
    assert np.all(np.isfinite(d['x_pre_serve'][served])) and np.all(np.isfinite(d['x_post_serve'][served]))
    annual=json.loads(gzip.decompress((old/'annual_coffee.json.gz').read_bytes()));months=np.array([r['month'] for r in annual['frames']]);out=dict(scope='Actual new monthly method observations, no interpolation; old point hot stages only annual intervals; witness is actual chosen qualifying neighbor, not sole causal parent',nodes={},edges=[],markets={})
    for j,name in enumerate(meta['names']):
        v=meta['nodes'][j];hot=(end[:,j]>=20)&eligible[:,j];old_hot=np.array([r['stages'][v]>= 'd' for r in annual['frames']]);hits=np.flatnonzero(old_hot);olds=[]
        for i in hits:
            if i==0 or not old_hot[i-1]:
                k=i
                while k+1<len(old_hot) and old_hot[k+1]:k+=1
                olds.append(dict(first_hot_observed=int(months[i]),first_hot_interval_left=int(months[i-1]) if i else None,last_hot_observed=int(months[k]),next_cold_observed=int(months[k+1]) if k+1<len(months) else None))
        events=[e for e in meta['events'] if e['node']==v and e['accepted'] and e['actual_delta']>0]
        out['nodes'][name]=dict(global_node=v,initial_market=sm['market_names'][int(d['market'][0,j])] if d['market'][0,j]>=0 else None,first_end6=first((end[:,j]>=6)&eligible[:,j]),first_end20=first(hot),first_sender_qualified=first(d['sender_eligible'][:,j]>0),sender_months=int(np.count_nonzero(d['sender_eligible'][:,j])),hot_segments=segments(hot),first_actual_positive_adj=first((d['adj_offer'][:,j]>0)&served[:,j]),first_actual_negative_market_offer=first((d['market_offer'][:,j]<0)&served[:,j]),transient_reaction_hot_but_end_cold_months=int(np.count_nonzero((d['x_post_reaction'][:,j]>=20)&(end[:,j]<20)&eligible[:,j])),first_accepted_external=events[0] if events else None,accepted_external_count=len(events),old_annual_hot_intervals=olds)
    for j in range(len(meta['nodes'])-1):
        u=meta['nodes'][j];v=meta['nodes'][j+1];witness=(d['adj_witness'][:,j+1]==u)&(d['adj_offer'][:,j+1]>0)&served[:,j+1]
        assert np.all((~witness)|(d['sender_eligible'][:,j]>0))
        t=first(witness);target20=out['nodes'][meta['names'][j+1]]['first_end20'];available=None
        if t is not None:
            stop=t
            while stop<6000 and d['sender_eligible'][stop,j]>0:stop+=1
            available=stop-t
        out['edges'].append(dict(source=meta['names'][j],target=meta['names'][j+1],first_source_eligible=first(d['sender_eligible'][:,j]>0),first_target_served_with_source_eligible=first(served[:,j+1]&(d['sender_eligible'][:,j]>0)),first_actual_chosen_witness=t,first_target_end20=target20,source_continuous_eligible_window_from_witness=available,target20_after_chosen_witness_months=target20-t if target20 is not None and t is not None else None,target20_precedes_chosen_witness=target20 is not None and (t is None or target20<t)))
    for mid in ['11','10']:
        m=sm['market_names'].index(mid);x=states['coffee_x'][:,m];I=states['coffee_I'][:,m];hot=np.flatnonzero(x>=20)
        if len(hot):
            start=int(hot[0]);stop=start
            while stop<6000 and x[stop]>=20:stop+=1
            peak=start+int(np.argmax(x[start:stop]));negative=first((I<0)&(np.arange(6000)>peak));cum=np.cumsum(np.where(np.arange(6000)>peak,np.maximum(-I,0.),0.))
            onset=dict(first_negative_after_first_episode_peak=negative,first_abs_negative_atleast_J=first((I<=-.18)&(np.arange(6000)>peak)),first_abs_negative_atleast1=first((I<=-1.)&(np.arange(6000)>peak)),first_cumulative_negative1=first(cum>=1.),first_cumulative_negative10=first(cum>=10.),note='Thresholds diagnose amplitude only, not model gates. Original first-negative clock retained.')
        else:start=peak=None;onset=None
        out['markets'][mid]=dict(first20=start,first_episode_peak=peak,peak_x=float(x.max()),max_N=int(states['coffee_N'][:,m].max()),min_I=float(I.min()),negative_diagnostics=onset,old_C96_first20=first(prior_states['coffee_x'][:,m]>=20))
    out['npz_sha256']=hashlib.sha256((run/'bridge_monthly.npz').read_bytes()).hexdigest()
    return out

def plot(run,old,summary,destination):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    d=arrays(run/'bridge_monthly.npz');meta=read(run/'bridge_metadata.json');a=arrays(run/'market_state_monthly.npz');sm=read(run/'market_state_metadata.json');prior=arrays(old/'market_state_monthly.npz')
    end=np.where(d['served'].astype(bool),d['x_post_serve'],d['x_post_reaction']);valid=d['recipient_eligible'].astype(bool);years=1337+d['months']/12
    firsts=[summary['nodes'][n]['first_end20'] for n in ['constantinople','hiambouli','sliven','tarnovo'] if summary['nodes'][n]['first_end20'] is not None];left=max(0,min(firsts)-48) if firsts else 2000;right=min(6000,max(firsts)+240) if firsts else 3600
    fig,axes=plt.subplots(4,1,figsize=(14,13),layout='constrained',sharex=True)
    for mid,color in [('11','#276a9c'),('10','#4b8c68')]:
        m=sm['market_names'].index(mid);axes[0].plot(years,a['coffee_x'][:,m],color=color,label='Actual market '+mid);axes[0].plot(years,prior['coffee_x'][:,m],color=color,ls='--',alpha=.45,label='Old C96 market '+mid)
    out=axes[0].twinx();m=sm['market_names'].index('11');out.plot(years,a['coffee_I'][:,m],color='#bd6b34',lw=.9,label='m11 actual I');out.set_ylabel('Market11 base I');out.axhline(0,color='#bd6b34',lw=.4);axes[0].set_ylabel('Market x');axes[0].legend(ncol=2,fontsize=8,loc='upper left');axes[0].set_title('Constantinople (m11) to Tarnovo (m10): actual monthly bridge, not an inferred route',loc='left')
    matrix=np.where(valid,end,np.nan).T;im=axes[1].imshow(matrix[:,left:right],aspect='auto',interpolation='nearest',origin='upper',extent=[1337+left/12,1337+right/12,len(meta['names'])-.5,-.5],vmin=0,vmax=100,cmap='viridis');axes[1].set_yticks(range(len(meta['names'])));axes[1].set_yticklabels(meta['names'],fontsize=8);axes[1].axhline(7.5,color='white',lw=2);axes[1].text(1337+left/12+.5,7.45,'m11 -> m10 boundary',color='white',fontsize=8);fig.colorbar(im,ax=axes[1],label='Actual month-end x')
    for j,name in enumerate(meta['names']):
        t=summary['nodes'][name]['first_sender_qualified']
        if t is not None and left<=t<right:axes[1].scatter([1337+t/12],[j],marker='x',color='white',s=25)
    olddata=json.loads(gzip.decompress((old/'annual_coffee.json.gz').read_bytes()));oldmonths=np.array([r['month'] for r in olddata['frames']]);oldyears=1337+oldmonths/12
    for name,color in [('elhovo','#8a7053'),('hiambouli','#386f9c'),('sliven','#3f8a67'),('tarnovo','#a34d4b')]:
        j=meta['names'].index(name);axes[2].plot(years,end[:,j],label=name+' actual monthly',color=color,lw=1.2);v=meta['nodes'][j];sample=np.array([np.frombuffer(base64.b64decode(r['values_b64']),dtype='<u2')[v] for r in olddata['x_frames']],dtype=float)*100/65535;axes[2].scatter(oldyears,sample,s=8,color=color,alpha=.45,label=name+' old annual points')
    axes[2].set_ylabel('Location x');axes[2].axhline(20,color='#758188',ls=':',lw=.8);axes[2].legend(ncol=2,fontsize=7,loc='upper left')
    hi=meta['names'].index('hiambouli');sl=meta['names'].index('sliven');tar=meta['names'].index('tarnovo');con=meta['names'].index('constantinople')
    flags=np.array([d['sender_eligible'][:,hi],d['served'][:,sl],((d['adj_witness'][:,sl]==meta['nodes'][hi])&(d['adj_offer'][:,sl]>0)),d['sender_eligible'][:,sl],d['sender_eligible'][:,tar],d['accepted_external_delta'][:,con]>0],dtype=float)
    axes[3].imshow(flags[:,left:right],aspect='auto',interpolation='nearest',origin='upper',extent=[1337+left/12,1337+right/12,5.5,-.5],vmin=0,vmax=1,cmap='Greens');axes[3].set_yticks(range(6));axes[3].set_yticklabels(['Hiambouli sender eligible','Sliven actually served','Chosen Hiambouli -> Sliven witness','Sliven sender eligible','Tarnovo sender eligible','Constantinople external injection'],fontsize=8);axes[3].set_xlabel('Simulation year; white x = first actual sender qualification')
    for ax in [axes[0],axes[2]]:ax.grid(alpha=.15)
    for ax in axes:ax.set_xlim(1337+left/12,1337+right/12)
    fig.savefig(destination,dpi=160);plt.close(fig)
