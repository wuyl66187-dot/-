"""Run python engineering.py in this folder. Units: t, months, 2024 USD."""
import numpy as np, csv, math
sites=np.array([54,3519,704,5900,379,379,487,920,271,162])
early=np.array([10,650,130,1090,70,70,90,170,50,30])
G=.75*(26760250*52.5+214083*75.125+585918*1416.404)
B=.75*11754*13.15
days=[31,28,31,30,31,30,31,31,30,31,30,31]
def calendar(s):
    w=[]
    for t,d in enumerate(days):
        k=s*(t+1)//12-s*t//12
        v=np.diff(np.arange(d+1)[:,None]*k//d,axis=0)
        w.append((v[:,3],v.sum(1)-v[:,3]))
    return w
normal,slow=map(calendar,[sites,early])

def stage(dv=1924,dry=20):
    prop=(125+dry)*math.expm1(dv/(451*9.80665))
    return dry+prop,prop/6.5,prop*5.5/6.5
def storage(L=.01,d=100):
    r=(1-L)**(1/365)
    stock=60*d
    for i in range(365): stock=(stock+d)/r
    shipped=(stock+2000)/(1-L)
    return stock,shipped,math.ceil(shipped*1.1/125)
def yearly(year,growth):
    total=min(12775,round(236*(1+growth)**(25+year)))
    raw=early*total/2360
    k=np.floor(raw).astype(int)
    k[np.argsort(k-raw,kind='stable')[:total-k.sum()]]+=1
    assert sum(k)==total
    return calendar(k)
def trial(H=900,bc=13.15,grid=100,growth=.10,loss=.001,down=.02,n=1000,seed=261212,L=.01,d=100,dv=1924,dry=20,pads=1450,split=True,stop=2,reserve=0,oxygen=0):
    f,h2,ox=stage(dv,dry)
    h2*=1+reserve
    ox*=1+reserve
    f=dry+h2+ox
    water=storage(L,d)[2]
    ra,rg,rt=[np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(3)]
    target=800000+water
    ga=1416.404
    aa=(125+f)*.15*grid+15.025*h2+oxygen*ox
    a,g,ok,fail,finish,o1,o2=[np.zeros(n,dtype=int) for _ in range(7)]
    day=0
    for t in range(H-1):
        m=t%12
        if m==0:
            left=np.full(n,int(B/bc))
            windows=yearly(t//12,growth)
        # Reserve a separate water campaign after construction. No mixing within a month.
        need=np.where((t>=H-13)&(ok>=800000),target,800000)
        # Each harbor has two lanes. Prepack complete loads one month earlier.
        k=int(179000/24/(125+f))
        h=(6-rt.binomial(6,down,n))*k if t else 0
        x=np.minimum(np.minimum(h,need-ok),np.floor((G-ga*g-aa*a)/aa).astype(int))
        x=np.minimum(x,pads)
        a+=x
        bad=ra.binomial(x,loss)
        ok+=x-bad
        fail+=bad
        space=pads-x
        quota=np.minimum(left,np.floor((G-ga*g-aa*a)/ga).astype(int))
        u,v=windows[m]
        for i in range(len(u)):
            day+=1
            if t==60: continue
            avail=np.minimum(np.minimum(quota,space),need-ok)
            y=np.minimum(avail,u[i]*(day>o1))
            z=np.minimum(avail-y,v[i]*(day>o2))
            b=rg.binomial(y,loss)
            c=rg.binomial(z,loss)
            if split:
                o1[b>0]=day+stop
                o2[c>0]=day+stop
            else:
                o1[(b+c)>0]=day+stop
                o2=o1
            ok+=y+z-b-c
            fail+=b+c
            g+=y+z
            quota-=y+z
            left-=y+z
            space-=y+z
        assert min(space.min(),left.min())>=0
        finish[(ok==target)&(finish==0)]=t+2
    assert np.all(ok+fail==a+g) and np.all(ga*g+aa*a<=G+.01)
    p=np.mean(ok==target)
    r=1.96
    lo=(p+r*r/(2*n)-r*np.sqrt(p*(1-p)/n+r*r/(4*n*n)))/(1+r*r/n)
    cost=(a*(52.5+.06*(125+f))+g*150)/1e6
    return [int(p*n+.01),round(lo*100,2),round(np.mean(target-ok)*125/1e6,4),round(cost.mean(),3),round((ga*g+aa*a).mean()/1e9,4),round(a.mean()),round(g.mean()),np.median(finish[finish>0]) if p else '-']

cases={'50 immediate':dict(H=600,growth=.20,bc=9.5,grid=200),'64 immediate':dict(H=768,growth=.20,grid=150),'70':dict(H=840),'72':dict(H=864),'75':{},'80':dict(H=960),'85':dict(H=1020),'90':dict(H=1080)}
def output(cases,file):
    with open(file,'w',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['case','passes','lowerPct','meanGapMt','meanVariableTUSD','meanGHGGt','meanA','meanG','medianMonthSuccess'])
        for k,v in cases.items():
            x=trial(**v)
            print(k,x,flush=True)
            w.writerow([k]+x)
            fp.flush()
if __name__=='__main__':output(cases,'engineering.csv')

