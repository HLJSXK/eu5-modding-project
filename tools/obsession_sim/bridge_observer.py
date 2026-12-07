"""Read-only observer of actual bridge node updates. No queue/U/RNG mutation."""
from pathlib import Path
import json,hashlib
import numpy as np
NAMES=('uskudar','constantinople','silivri','corlu','malgara','kirklareli','elhovo','hiambouli','sliven','tryavna','tarnovo')

class BridgeObserver:
    def __init__(self,run,graph,months):
        self.run=run;self.sim=sim=run.sims['coffee'];self.nodes=np.array([graph.names.index(n) for n in NAMES],dtype=int);self.column={int(v):i for i,v in enumerate(self.nodes)};self.months=months
        ints=('served','sender_eligible','recipient_eligible','owner','market','adj_witness')
        floats=('x_pre_reaction','x_post_reaction','f_pre_reaction','f_post_reaction','x_pre_serve','x_post_serve','B','receiver_factor','market_base','market_offer','adj_offer','continuous_source_offer','accepted_external_delta')
        self.a={name:np.zeros((months,len(self.nodes)),dtype=np.int32 if name in ints else np.float64) for name in ints+floats}
        self.a['adj_witness'][:]=-1
        for name in ('x_pre_serve','x_post_serve','B','receiver_factor'):self.a[name][:]=np.nan
        reaction=sim.local_reaction
        def observed_reaction():
            t=sim.t;state=run.state;ids=self.nodes
            self.a['x_pre_reaction'][t]=sim.x[ids];self.a['f_pre_reaction'][t]=sim.fatigue[ids]
            self.a['sender_eligible'][t]=sim.sender_snapshot[ids]
            self.a['owner'][t]=state.owner[ids];self.a['market'][t]=state.market[ids]
            eligible=(state.owner[ids]>=0)&(state.market[ids]>=0)&~sim.zone_mask[ids]
            if 'market' in run.disabled_rules:eligible[:]=False
            self.a['recipient_eligible'][t]=eligible
            self.a['market_base'][t]=np.array([sim.market_strength[m] if m>=0 else 0. for m in state.market[ids]])
            result=reaction();self.a['x_post_reaction'][t]=sim.x[ids];self.a['f_post_reaction'][t]=sim.fatigue[ids];return result
        sim.local_reaction=observed_reaction
        terms=sim.local_terms
        def observed_terms(v,p,retention,old=None):
            result=terms(v,p,retention,old)
            if v in self.column:
                t=sim.t;j=self.column[v];state=run.state;profile=run.config['profiles']['coffee'];country=int(state.owner[v])
                # These getters are pure in the physical runtime: no ledger, queue or RNG changes.
                B=run.preemption_load('coffee',v);mult=run.multiplier('coffee',country,t)
                aff=profile.get('affinity',1.)*profile.get('religion_group',{}).get(state.religion_group[v],1.)*profile.get('culture',{}).get(state.culture[v],1.)
                self.a['B'][t,j]=B;self.a['receiver_factor'][t,j]=aff*mult/(1+B);self.a['market_offer'][t,j]=result[2]
            return result
        sim.local_terms=observed_terms
        serve=sim._serve
        def observed_serve(t):
            v=sim.head;j=self.column.get(v)
            if j is not None:
                self.a['served'][t,j]=1;self.a['x_pre_serve'][t,j]=sim.x[v];self.a['continuous_source_offer'][t,j]=sim.sources.get(v,0.)
            result=serve(t)
            if j is not None:self.a['x_post_serve'][t,j]=sim.x[v]
            return result
        sim._serve=observed_serve
        adjacency=sim.any_hot_adjacency_input
        def observed_adjacency(v,p):
            amount=adjacency(v,p)
            if v in self.column:
                t=sim.t;j=self.column[v];self.a['adj_offer'][t,j]=amount;sample=sim.adjacency_sample
                self.a['adj_witness'][t,j]=int(sample[2]) if sample and sample[0]==v and sample[2] is not None else -1
            return amount
        sim.any_hot_adjacency_input=observed_adjacency
        inject=sim.inject
        def observed_inject(v,amount,kind,source=None):
            before=float(sim.x[v]) if v>=0 else 0.;result=inject(v,amount,kind,source)
            if result and v in self.column:self.a['accepted_external_delta'][sim.t,self.column[v]]+=float(sim.x[v])-before
            return result
        sim.inject=observed_inject

    def save(self,out,events):
        path=out/'bridge_monthly.npz';np.savez_compressed(path,months=np.arange(self.months,dtype=np.int32),**self.a)
        witness=np.unique(self.a['adj_witness']);witness=witness[witness>=0]
        metadata=dict(nodes=self.nodes.tolist(),names=list(NAMES),scope='Pure observer of normal physics only; no diagnostic scheduling; actual chosen any-hot witness is not unique causal parent',phases=dict(sender='Month-start frozen before prepare/inject/reaction',reaction='Before/after actual private reaction, after accepted prepare injections',serve='Before/after actual node service; no serve represented by NaN state/B/factor and0actual offers',market_offer='Actual post-affinity/policy/B signed shared input',adj_offer='Actual return from single original adjacency call',accepted_external_delta='Actual inject write delta aggregated within month, may occur before/after private reaction; distinct from continuous source added in serve'),witness_names={str(int(v)):self.run.timeline.graph.names[int(v)] for v in witness},npz_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),months=self.months,events=[e for e in events if e['good']=='coffee' and e['node'] in self.column])
        def encode(value):
            if isinstance(value,np.generic):return value.item()
            if isinstance(value,np.ndarray):return value.tolist()
            raise TypeError(type(value).__name__)
        (out/'bridge_metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2,default=encode)+'\n',encoding='utf-8')
