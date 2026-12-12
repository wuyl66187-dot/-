import numpy as np, csv
from pathlib import Path
import matplotlib.pyplot as plt
from engineering import stage, storage, yearly, G
def read(f):
    with open(f,newline='') as fp:return {r['case']:r for r in csv.DictReader(fp)}
base=read('engineering.csv')|read('sensitivity.csv')
final=read('design.csv')
p=Path('figures-26B')
def pair():
    fig,ax=plt.subplots(1,2,figsize=(9,2.7),layout='constrained')
    for a in ax:
        a.spines[['top','right']].set_visible(False)
        a.grid(axis='y',alpha=.25)
        a.set_axisbelow(True)
        a.tick_params(labelsize=9)
    return fig,ax
fig,(a,b)=pair()
x=np.loadtxt('renewal.csv',delimiter=',',skiprows=1)
for i,name,c in [(4,'All sites, pooled','#0a706b'),(6,'Fixed routes','#a34729')]:
    ss=np.unique(x[:,0])
    mm=[np.median(x[x[:,0]==s,i]) for s in ss]
    a.plot(ss,mm,'o-',label=name,color=c)
a.axhline(600,c='grey',ls=':')
a.legend(frameon=False,fontsize=9)
a.set(xlabel='Local grounding (days)',ylabel='Median arrival month')
v=read('replay.csv')
names=['dual-synchronized-no-rocket-fault','dual-independent-no-rocket-fault','dual-synchronized','dual-independent','dual-fleet-wide']
b.barh(range(5),[int(v[n]['gap95'])/1000 for n in names],color=['#7b9999','#0a706b','#7b9999','#0a706b','#a34729'])
b.set_yticks(range(5),['Sync / no loss','Split / no loss','Sync / local','Split / local','Split / fleet'])
b.set_xlabel('95th percentile peak gap (kt)')
fig.savefig(p/'04_replay.pdf')
fig,(a,b)=pair()
for rate,c in [(.08,'#a34729'),(.1,'#0a706b'),(.12,'#6b7c98')]:
    a.plot(range(2050,2081),[sum(sum(s)+sum(t) for s,t in yearly(j,rate)) for j in range(31)],label=f'{rate:.0%}',color=c)
a.axhline(8815,color='#444',ls=':',label='BC ceiling')
a.legend(frameon=False,ncol=2,fontsize=8,loc='lower right')
a.set(ylabel='Ground windows per year',xlabel='Year',ylim=(0,14000))
for data,c,name in [(base,'#0a706b','Descent only'),(final,'#a34729','Design case')]:
    yy=[y for y in range(75,81) if str(y) in data]
    b.plot(yy,[float(data[str(y)]['meanGapMt']) for y in yy],'o-',label=name,color=c)
b.set(xlabel='Years allowed',ylabel='Mean shortfall (Mt)')
b.legend(frameon=False,fontsize=9)
fig.savefig(p/'09_engineering.pdf')
for loss in [0,.01,.05,.1]:
    for d in [100,200]:
        s,w,n=storage(loss,d)
        assert (n-1)*125 < w*1.1 <= n*125
        q=w*(1-loss)-2000
        for j in range(365):q=q*(1-loss)**(1/365)-d
        assert abs(q-60*d)<1e-5
assert len(x)==6000 and len(v)==12
assert sum(1 for r in open('paths.csv'))==12009
assert [int(final[str(y)]['passes']) for y in range(77,81)]==[0,0,0,1000]
assert all(float(r['meanGHGGt'])<=G/1e9+.00005 for r in final.values())
print('Checks passed')
