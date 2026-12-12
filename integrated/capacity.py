from engineering import stage, yearly
for year in range(18):
    print(2050+year, sum(sum(a)+sum(b) for a,b in yearly(year,.10)))
for dv,reserve in [(1924,0),(2600,.05)]:
    _,h,o=stage(dv)
    f=20+(1+reserve)*(h+o)
    print(dv, f, (637681*125+26760500*125/(125+f))/1e6)
