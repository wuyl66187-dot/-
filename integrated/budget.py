import csv
from engineering import G, stage
with open('design.csv') as fp:
    row=next(r for r in csv.DictReader(fp) if r['case']=='80')
a,g=int(row['meanA']),int(row['meanG'])
_,h,o=stage(2600)
supply=1.05*(15.025*h+.35*o)
energy=(145+1.05*(h+o))*.15
print('grid limit',((G-g*1416.404)/a-supply)/energy)
print('route crossover',(1416.404-supply)/energy)
