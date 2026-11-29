"""Pure monthly marker and coffee receiver instrumentation, no U/RNG/state edits."""
from pathlib import Path
import json
import numpy as np
class TraditionObserver:
    def __init__(self,run,graph,months):
        self.run=run;self.months=months;self.markers={g:np.zeros((months,len(s.market_marker)),dtype=bool) for g,s in run.sims.items()};self.first={g:np.where(s.market_marker,0,-1).astype(int) for g,s in run.sims.items()}
        self.initial={g:dict(origin_market_ids=[run.timeline.market_names[i] for i in np.flatnonzero(s.origin_market_mask)],initial_origin_nodes=np.flatnonzero(s.origin_node_mask).tolist(),initial_x=s.x[s.origin_node_mask].tolist(),initial_f=s.fatigue[s.origin_node_mask].tolist()) for g,s in run.sims.items()}
        centers=[graph.names.index(n) for n in ['lisbon','madrid']];self.nodes=sorted(set(centers)|{v for c in centers for v in graph.incoming[c]});self.index={v:i for i,v in enumerate(self.nodes)};self.names=[graph.names[v] for v in self.nodes]
        self.arrays={k:np.zeros((months,len(self.nodes)),dtype=bool if k=='served' else float) for k in ['served','pre_x','pre_f','end_x','end_f','adj_received_offer','market_offer','market_receiving_offer','source_offer','source_receiving_offer','service_net_delta']}
        sim=run.sims['coffee'];original_adj=sim.any_hot_adjacency_input
        def adjacency(v,p):
            amount=original_adj(v,p)
            if v in self.index:self.arrays['adj_received_offer'][sim.t,self.index[v]]+=amount
            return amount
        sim.any_hot_adjacency_input=adjacency
        original_terms=sim.local_terms
        def terms(v,p,retention,old=None):
            result=original_terms(v,p,retention,old)
            if v in self.index:
                j=self.index[v];amount=float(result[2]);blocked=sim.full_fatigue_blocked(v);self.arrays['market_offer'][sim.t,j]+=amount;self.arrays['market_receiving_offer'][sim.t,j]+=min(0.,amount) if blocked else amount
            return result
        sim.local_terms=terms;original_serve=sim._serve
        def serve(t):
            v=sim.head;j=self.index.get(v);before=float(sim.x[v])
            if j is not None:
                self.arrays['served'][t,j]=True;self.arrays['pre_x'][t,j]=before;self.arrays['pre_f'][t,j]=sim.fatigue[v];offer=sim.sources.get(v,0.);self.arrays['source_offer'][t,j]=offer;self.arrays['source_receiving_offer'][t,j]=min(0.,offer) if sim.full_fatigue_blocked(v) else offer
            result=original_serve(t)
            if j is not None:self.arrays['service_net_delta'][t,j]=sim.x[v]-before
            return result
        sim._serve=serve
    def observe(self,month):
        for g,s in self.run.sims.items():
            self.markers[g][month]=s.market_marker;new=(self.first[g]<0)&s.market_marker;self.first[g][new]=month
        s=self.run.sims['coffee'];self.arrays['end_x'][month]=s.effective_values(0,s.n)[self.nodes];self.arrays['end_f'][month]=s.fatigue[self.nodes]
    def save(self,out):
        np.savez_compressed(out/'tradition_monthly.npz',**{g+'_marker':a for g,a in self.markers.items()})
        np.savez_compressed(out/'coffee_receiver_monthly.npz',**self.arrays)
        meta=dict(initial=self.initial,market_names=self.run.timeline.market_names,first_marker={g:v.tolist() for g,v in self.first.items()},receiver_nodes=self.nodes,receiver_names=self.names,semantics='Pure actual service instrumentation. adj_received_offer is returned only when reception gate permits; offers precede aggregate clipping/write and are not isolated causal net changes. market_offer may be positive while full-fatigue market_receiving_offer is zero. served=false is no observed service, not assumed lack of earlier input. Marker monthly is post-market snapshot state.')
        (out/'tradition_metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
