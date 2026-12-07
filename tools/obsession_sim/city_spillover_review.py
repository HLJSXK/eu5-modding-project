"""Read only masked annual real-x replay for Lisbon/London spillover figures."""
from pathlib import Path
import base64,gzip,hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from .graph import load_json
ROOT=Path(__file__).resolve().parents[2]
SITE=ROOT/'docs/design/obsession/experiments/parameter_tuning/replay'
OUT=ROOT/'docs/design/obsession/experiments/city_spillover'
CITIES={'lisbon':2708,'london':381}

def main():
    OUT.mkdir(exist_ok=True)
    g=load_json(ROOT/'tmp/obsession_real/eu5_1337.json')
    neighborhoods={}
    for name,c in CITIES.items():
        one=set(g.incoming[c]);two={u for v in one for u in g.incoming[v]}-one-{c}
        neighborhoods[name]=dict(center=c,one_hop=sorted(one),two_hop=sorted(two))
    report=dict(format='obsession.city-spillover/1',note='Annual observed samples only. Masked nodes have no decoded outcome series. First20/peaks are sampled, not exact monthly events.',config=dict(p=.008,T=.1,eps=.002,beta=0),neighborhoods=neighborhoods,goods={})
    for good in ['coffee','tea','tobacco']:
        path=SITE/(good+'.json.gz');raw=path.read_bytes();d=json.loads(gzip.decompress(raw));hidden=set(d['masked_nodes'])
        ids=sorted(set(v for n in neighborhoods.values() for v in [n['center']]+n['one_hop']+n['two_hop'] if v not in hidden))
        # Cast BEFORE arithmetic: uint16 * 100 would overflow.
        x=np.array([np.frombuffer(base64.b64decode(f['values_b64']),dtype='<u2')[ids].astype(np.float64)*(100/65535) for f in d['x_frames']])
        f=np.array([np.frombuffer(base64.b64decode(v['values_b64']),dtype=np.uint8)[ids].astype(float)/255 for v in d['fatigue_frames']])
        months=[v['month'] for v in d['frames']];years=np.array(months)/12+1337
        assert x.max()<=100 and x.max()>20
        rows={}
        for name,n in neighborhoods.items():
            nodes={}
            for v in [n['center']]+n['one_hop']+n['two_hop']:
                item=dict(name=g.names[v],node=v,masked=v in hidden,neighbors=list(g.incoming[v]),region=g.attrs['region'][v])
                if v not in hidden:
                    j=ids.index(v);a=x[:,j];hot=np.flatnonzero(a>=20);peak=int(np.argmax(a));episodes=[];start=None
                    for i,flag in enumerate(a>=20):
                        if flag and start is None:start=i
                        if start is not None and (not flag or i==len(a)-1):
                            episodes.append(dict(first_observed_year=float(years[start]),first_below20_year=float(years[i]) if not flag else None,last_observed_hot_year=float(years[i-1] if not flag else years[i])));start=None
                    item.update(x=a.tolist(),f=f[:,j].tolist(),first20_observed=float(years[hot[0]]) if len(hot) else None,peak_observed=float(a[peak]),peak_year=float(years[peak]),hot_episodes_observed=episodes)
                nodes[str(v)]=item
            rows[name]=dict(**n,nodes=nodes)
        report['goods'][good]=dict(source_sha256=hashlib.sha256(raw).hexdigest(),months=months,years=years.tolist(),cities=rows)
    dest=OUT/'annual_trajectories.json';dest.write_text(json.dumps(report,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    font=Path('C:/Windows/Fonts/msyh.ttc')
    if font.exists():font_manager.fontManager.addfont(str(font));plt.rcParams['font.family']=font_manager.FontProperties(fname=str(font)).get_name()
    plt.rcParams.update({'axes.unicode_minus':False,'font.size':12,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(2,2,figsize=(16,9),layout='constrained',gridspec_kw={'height_ratios':[2,1]})
    for col,(city,window,title) in enumerate([('lisbon',(1490,1585),'里斯本：咖啡热源存在，五邻居均未点火'),('london',(1545,1745),'伦敦：1557早波失败，1689晚波才外溢')]):
        data=report['goods']['coffee'];years=np.array(data['years']);c=data['cities'][city];center=c['nodes'][str(c['center'])];neighbors=[c['nodes'][str(v)] for v in c['one_hop']];ax=axes[0,col]
        ax.plot(years,center['x'],color='#9c3927',lw=2.5,label='中心 x')
        for i,n in enumerate(neighbors):ax.plot(years,n['x'],lw=1.2,alpha=.8,label=n['name'])
        ax.axhline(20,color='#333',ls='--',lw=1,label='阶段20线');ax.axhline(10,color='#888',ls=':',lw=1,label='局部反应T×100=10（非含先占点火阈）')
        ax.set(xlim=window,ylim=(-1,104),title=title,ylabel='真实帧强度 x');ax.grid(alpha=.18)
        if city=='london':ax.legend(fontsize=9,ncol=1,loc='upper center',bbox_to_anchor=(.43,.98))
        else:ax.legend(fontsize=9,ncol=2,loc='upper right')
        af=axes[1,col];af.plot(years,center['f'],color='#6b4d88',lw=2,label='中心疲劳 f');af.plot(years,np.max([n['f'] for n in neighbors],axis=0),color='#668b48',label='五邻居最大 f');af.set(xlim=window,ylim=(0,.55),xlabel='年份（年度月末样本）',ylabel='疲劳 f');af.grid(alpha=.18);af.legend(fontsize=10)
    fig.suptitle('推荐 p=.008 / T=.10 / ε=.002 / β=0：落点是否向邻居传播？',fontsize=19)
    fig.supxlabel('每点来自实际年度帧；连线仅引导视线，不代表月内插值。x量化步长≈.001526，f量化1/255。',fontsize=11)
    fig.savefig(OUT/'coffee_lisbon_london.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(3,1,figsize=(12,10),layout='constrained',sharex=True)
    for ax,good,label in zip(axes,['coffee','tea','tobacco'],['咖啡：邻居峰值仅约2.18','茶：1492年五邻居均达到20','烟草：1521年五邻居均达到20']):
        data=report['goods'][good];years=data['years'];c=data['cities']['lisbon'];center=c['nodes'][str(c['center'])];neighbors=[c['nodes'][str(v)] for v in c['one_hop']]
        ax.plot(years,center['x'],color='#9c3927',lw=2,label='里斯本中心');ax.plot(years,np.max([n['x'] for n in neighbors],axis=0),color='#2d7664',lw=2,label='五邻居最大x');ax.axhline(20,color='#333',ls='--',lw=1);ax.axhline(10,color='#888',ls=':',lw=1);ax.set(xlim=(1480,1580),ylim=(-1,104),title=label,ylabel='强度 x');ax.grid(alpha=.18);ax.legend(fontsize=10)
    axes[-1].set_xlabel('年份（年度月末样本）');fig.suptitle('同一个里斯本落点：咖啡不外溢，茶/烟草能外溢',fontsize=18);fig.supxlabel('伦敦茶/烟草及一跳邻居为留出屏蔽范围，不读取、不画作零。',fontsize=11);fig.savefig(OUT/'lisbon_three_goods.png',dpi=160);plt.close(fig)
    print(dest);print(OUT/'coffee_lisbon_london.png');print(OUT/'lisbon_three_goods.png')
if __name__=='__main__':main()
