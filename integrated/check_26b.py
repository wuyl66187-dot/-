"""独立复核 26B 的若干结论。使用 Python 3 和 NumPy，直接运行即可。"""
import math
import numpy as np

# 按项目 data/figure_launch_capacity.csv，依次为 AK CA CN FL GF IN KZ NZ TX VA
SITES = np.array([54,3519,704,5900,379,379,487,920,271,162])
RAMP = np.array([10,650,130,1090,70,70,90,170,50,30])
DAYS = [31,28,31,30,31,30,31,31,30,31,30,31]
M = 100_000_000
E = 26_760_250
N = (M-E)//125
A = 214083
GHG_CAP = .75*(E*52.5 + A*75.125 + N*1416.404)
BC_CAP = .75*11754*13.15

def transport():
    # 式 (4) 按三个港合计，以整数吨计。到货月 H 对应 H-1 月发射。
    elevator = 0
    first = {}
    for H in range(2, 2300):
        t = H-1
        elevator = min(44750*(t-1),elevator+375*(1432*t//12-1432*(t-1)//12))
        ground = int((SITES*t//12).sum())*125
        for name,amount in [('elevator',elevator),('ground',ground),('both',elevator+ground)]:
            if amount >= M:
                first.setdefault(name,H)
        if H in (563,564,600):
            print('month, elevator, ground, combined capacity',H,elevator,ground,elevator+ground)
        if H == 600:
            assert elevator == E and ground == 79_710_125
    assert first == {'both':564,'ground':753,'elevator':2237}
    print('first month',first)
    cost = (60000*E+52500000*A+150000000*N+6*200000000+3320*5000000/12)/1e12
    print('Table 4 cost, trillion USD',cost)
    for kwh in [50_000,150_000,300_000]:
        cross = (1416.404-75.125)/125*1e6/kwh
        budget = (GHG_CAP-N*1416.404-A*75.125)*1e6/E/kwh
        print('kWh/t, route crossover, fixed plan max grid g/kWh',kwh,cross,budget)
    annual = int(BC_CAP/9.8)
    direct = 48*annual + min(annual,12775-int((SITES//12).sum())) + min(annual,int((SITES*11//12).sum()))
    assert direct == 591166
    gross = 598*44750
    max_payload = gross*125/130
    print('5 t hydrogen scenario: cargo bound, deficit',max_payload+direct*125,M-max_payload-direct*125)
    print('optimistic fuel limit t/flight',gross/(800000-direct)-125)

def water():
    # 以 1/11 吨为单位。最少累计班数按月向上取整，可重建图 6。
    s = (44500-2000)*11-321*1250
    low,peak = s,s
    flights = []
    pre = []
    for days in DAYS:
        pre.append(s/11)
        n = math.ceil(((6000+100*days)*11-s)/1250)
        flights.append(n)
        s += n*1250
        peak = max(peak,s)
        s -= days*1100
        low = min(low,s)
    assert sum(flights)==321 and low==6000*11
    print('monthly routine flights',flights)
    print('buffered pre-occupancy, low, peak',pre[0]+11000,low/11+9000,peak/11+9000)
    print('Apr 1 interruption, stock after 90 days / before Jul 1',pre[3]+9000-9000,pre[3]+9000-9100)

def windows(slots):
    result=[]
    for month,days in enumerate(DAYS,1):
        monthly = slots*month//12-slots*(month-1)//12
        result.append(np.diff(np.arange(days+1)[:,None]*monthly//days,axis=0).sum(axis=1))
    return np.concatenate(result)

def simulation(bc, ramp, stop, extra=0, count=1000, seed=20261205):
    # 表 12 的独立实现。extra 表示另需成功到达的整班/部分载荷班次。
    # 未计入住后月度水运。次数上限包含失败尝试。假定每日同时发射，次日起停飞。
    rng = np.random.default_rng(seed)
    main = windows(SITES)
    start = windows(RAMP)
    remaining = np.full(count,N+extra)
    quota = np.full(count,int((GHG_CAP-E*30-A*75.125)/1416.404))
    opening = np.zeros(count,dtype=int)
    for y in range(50):
        budget = np.full(count,int(BC_CAP/bc))
        slots = start if y<ramp else main
        for d, k in enumerate(slots):
            if y==49 and d>=334:
                break
            if y==5 and d<31:
                continue
            day = y*365+d
            attempts = np.minimum(np.minimum(budget,quota),np.minimum(remaining,k))
            attempts[opening>day]=0
            failures = rng.binomial(attempts,.001)
            remaining -= attempts-failures
            budget -= attempts
            quota -= attempts
            opening[failures>0] = day+stop+1
    ok = int((remaining==0).sum())
    p = ok/count
    z = 1.95996398454
    mid = (p+z*z/(2*count))/(1+z*z/count)
    half = z*math.sqrt(p*(1-p)/count+z*z/(4*count**2))/(1+z*z/count)
    print('BC, ramp, stop, extra, passes, Wilson 95%, mean missing flights',
          bc,ramp,stop,extra,ok,round(max(0,mid-half),5),round(min(1,mid+half),5),remaining.mean())
    if not extra:
        print('mean landed Mt', (M-remaining.mean()*125)/1e6)
    return ok

def two_fleets(stop, extra, count=1000, seed=20261205):
    # 新增对照。佛州使用独立机型，其他九场共用另一机型。先用佛州窗口。
    # 两机型的有效载荷、排放、失败率相同。2055 年 1 月同时停飞。
    w = [windows(SITES[3:4]), windows(np.delete(SITES,3))]
    assert np.all(w[0]+w[1]==windows(SITES))
    rng = np.random.default_rng(seed)
    remaining = np.full(count,N+extra)
    quota = np.full(count,int((GHG_CAP-E*30-A*75.125)/1416.404))
    opening = np.zeros((2,count),dtype=int)
    for y in range(50):
        budget = np.full(count,int(BC_CAP/9.8))
        for d in range(334 if y==49 else 365):
            if y==5 and d<31:
                continue
            day = y*365+d
            # 当日两组计划均在观察失败之前确定
            available = np.minimum(np.minimum(budget,quota),remaining)
            for fleet in range(2):
                attempts = np.minimum(available,w[fleet][d])
                attempts[opening[fleet]>day]=0
                available -= attempts
                failures = rng.binomial(attempts,.001)
                remaining -= attempts-failures
                budget -= attempts
                quota -= attempts
                opening[fleet,failures>0] = day+stop+1
    print('two fleets: stop, extra, passes, mean missing flights',
          stop,extra,int((remaining==0).sum()),remaining.mean())

if __name__ == '__main__':
    transport()
    water()
    results = [simulation(*case) for case in
               [(9.8,0,0),(9.8,0,1),(9.8,0,2),(9.8,0,4),(9.8,4,0),(13.15,0,0)]]
    print('matches reported samples:',results==[1000,1000,935,0,0,0])
    for extra in [71,150]:
        simulation(9.8,0,2,extra)
    for stop in [2,4]:
        two_fleets(stop,150)
