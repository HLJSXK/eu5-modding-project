"""Offline budget-conserving tables; same membership alpha as the runtime."""
import argparse
import csv
import json
import math
import sys
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
POPS = ('nobles','clergy','burghers','laborers','peasants','soldiers','tribesmen')
CLASSES = ('necessity','daily','luxury')
SCALE = 100000

def read_csv(name):
    with (ROOT/'data'/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def baselines(config):
    members = {}
    for r in read_csv('goods_weights.csv'):
        members.setdefault(r['group'], set()).add(r['good'])
    subscriptions = read_csv('pop_group_baskets.csv')
    prices = {r['good']: Decimal(r['price']) for r in read_csv('demand_price_table.csv')}
    quantities = read_csv('target_demand.csv')
    result = {}
    for pop in POPS:
        totals = [Decimal(0)]*3
        fallback = Decimal(0)
        for row in quantities:
            value = Decimal(row[pop])*prices[row['good']]
            weights = [Decimal(0)]*3
            for sub in subscriptions:
                g = sub['group']
                if sub[pop]=='1' and row['good'] in members[g]:
                    weights[CLASSES.index(config['group_classes'][g])] += Decimal(1)
            if sum(weights):
                allocations = [value*w/sum(weights) for w in weights[:2]]
                allocations.append(value-sum(allocations))
            else:
                allocations = [value,Decimal(0),Decimal(0)]
                fallback += value
            totals = [a+b for a,b in zip(totals,allocations)]
        result[pop] = (totals, fallback)
    return result

def generate(config):
    powers = list(map(float, config['powers']))
    if len(powers)!=3 or not all(0 < p <= 2 for p in powers) or powers != sorted(powers) or powers[-1]-powers[0]>1:
        raise ValueError('require three ordered positive finite powers with span <= 1')
    maximum=Fraction(str(config['max_x']))
    count=config['segment_count']
    if maximum<=0 or count!=16: raise ValueError('require positive max_x and 16 segments')
    if 'breakpoints' in config:
        points = [Fraction(str(x)) for x in config['breakpoints']]
    else:
        points = [maximum*k/count for k in range(count+1)]
    if (len(points) != count+1 or points[0] != 0 or points[-1] != maximum
            or any(x0 >= x1 for x0, x1 in zip(points, points[1:]))):
        raise ValueError('require segment_count + 1 strictly increasing breakpoints from 0 to max_x')
    align_ticks = math.lcm(*(p.denominator for p in points))
    labels=[format(Decimal(x.numerator)/Decimal(x.denominator), 'f') for x in points]
    output = {'schema_version':2,'scale':SCALE,'axis':'funds / own baseline basket expenditure','range':[0,float(maximum)],'breakpoints':labels, 'classes':list(CLASSES),'parameters':config,'budget_quantization':{'baseline_alignment_ticks':align_ticks,'absolute_error_bound':str(Decimal(align_ticks)/SCALE)},'populations':{}}
    for pop,(totals,fallback) in baselines(config).items():
        baseline = int((sum(totals)*SCALE).to_integral_value(rounding=ROUND_HALF_UP))
        baseline += (-baseline)%align_ticks
        nodes=[]
        for k in range(count+1):
            x=float(points[k])
            weights=[float(t)*x**p for t,p in zip(totals,powers)]
            budget=int(baseline*points[k])
            values=[0,0,0]
            active=[j for j,w in enumerate(weights) if w>0]
            if active:
                for j in active[:-1]:
                    values[j]=int(budget*weights[j]/sum(weights))
                values[active[-1]]=budget-sum(values)
            nodes.append(values)
        for a,b in zip(nodes,nodes[1:]):
            if any(y<x for x,y in zip(a,b)):
                raise ValueError(f'{pop}: quantized expenditure is not monotone')
            if sum(a) and sum(b):
                if a[0]*sum(b)<b[0]*sum(a) or a[2]*sum(b)>b[2]*sum(a):
                    raise ValueError(f'{pop}: quantized category shares violate trends')
        segments=[]
        for i,(a,b) in enumerate(zip(nodes,nodes[1:])):
            step_i = points[i+1] - points[i]
            slopes=[Fraction(y-x)/step_i for x,y in zip(a,b)]
            segments.append({'x0':labels[i],'x1':labels[i+1],'slope_ticks':list(map(str,slopes)),'intercept_ticks':[str(Fraction(v)-m*points[i]) for v,m in zip(a,slopes)]})
        output['populations'][pop]={'breakpoints':labels,'baseline_ticks':baseline,'raw_baseline':str(sum(totals)),'baseline_quantization_delta':str(Decimal(baseline)/SCALE-sum(totals)),'baseline_class_values':list(map(str,totals)),'unsubscribed_necessity_fallback':str(fallback),'nodes_ticks':nodes,'segments':segments}
    return output

def evaluate(record, x):
    x=Fraction(x)
    points=list(map(Fraction,record['breakpoints']))
    if not points[0]<=x<=points[-1]: raise ValueError('outside supported range')
    i=next((i for i in range(len(points)-1) if x<=points[i+1]),len(points)-2)
    s=record['segments'][i]
    return [Fraction(b)+Fraction(m)*x for b,m in zip(s['intercept_ticks'],s['slope_ticks'])]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,default=ROOT/'data/engel_curves.json')
    parser.add_argument('--output',type=Path,default=ROOT/'docs/analysis/engel_curves')
    args=parser.parse_args()
    config=json.loads(args.config.read_text(encoding='utf-8-sig'))
    result=generate(config)
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'tables.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    with (args.output/'nodes.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f); writer.writerow(['population','x',*CLASSES,'total'])
        for pop,r in result['populations'].items():
            for i,values in enumerate(r['nodes_ticks']):
                writer.writerow([pop,r['breakpoints'][i],*[str(Decimal(v)/SCALE) for v in values],str(Decimal(sum(values))/SCALE)])
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    matplotlib.rcParams['svg.hashsalt']='sol-engel-v1'
    matplotlib.rcParams['font.sans-serif']=['Microsoft YaHei','SimHei','DejaVu Sans']
    matplotlib.rcParams['axes.unicode_minus']=False
    fig,axes=plt.subplots(4,2,figsize=(12,14))
    for ax,(pop,r) in zip(axes.flat,result['populations'].items()):
        xs=[float(result['range'][1])*i/800 for i in range(801)]
        totals=list(map(float,r['baseline_class_values']))
        for j,label in enumerate(('必需','日用','奢侈')):
            smooth=[]
            for x in xs:
                weights=[t*x**p for t,p in zip(totals,config['powers'])]
                smooth.append(r['baseline_ticks']/SCALE*x*weights[j]/sum(weights) if x and sum(weights) else 0)
            ax.plot(xs,smooth,alpha=.4,linestyle='--',color=['tab:blue','tab:orange','tab:green'][j])
            ax.plot(list(map(float,r['breakpoints'])),[v[j]/SCALE for v in r['nodes_ticks']],'.-',label=label,color=['tab:blue','tab:orange','tab:green'][j])
        ax.plot([0,result['range'][1]],[0,result['range'][1]*r['baseline_ticks']/SCALE],'k--',label='总支出 B×x')
        ax.set(title=dict(zip(POPS,('贵族','教士','市民','劳工','农民','士兵','部落民')))[pop],xlabel='资金 / 本人口基础篮子支出',ylabel='每原生人口单位月支出')
        ax.legend(fontsize=7); ax.grid(alpha=.2)
    axes.flat[-1].axis('off')
    axes.flat[-1].text(0.05,0.95,f'实线：16段拟合；淡虚线：平滑参考\n黑虚线：线性总支出\n范围：0 ≤ x ≤ {result["range"][1]:g}（购买力上限{(result["range"][1]-1)*100:+g}%）\n示范参数，尚未按存档校准\n原生人口单位 = 千人\n部落民基准支出为0，横轴无实际资金含义',transform=axes.flat[-1].transAxes,fontsize=10,linespacing=1.5,va='top')
    fig.tight_layout()
    fig.savefig(args.output/'curves.png',dpi=140)
    fig.savefig(args.output/'curves.svg',metadata={'Date':None})
    svg=args.output/'curves.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text(encoding='utf-8').splitlines())+'\n',encoding='utf-8')
    plt.close(fig)

if __name__=='__main__': main()
