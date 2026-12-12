import numpy as np,csv
from collections import defaultdict
rows=defaultdict(list)
for row in csv.reader(open('paths.csv')):
 if row[0]=='PATH' and row[1]!='scenario':rows[row[1]].append([float(i) for i in row[3:]])
with open('replay.csv','w',newline='') as fp:
 w=csv.writer(fp)
 w.writerow(['case','P50','P95','by700','gap95','stock95','lane95','CVaR','meanGap600'])
 for key,v in rows.items():
    a=np.array(v)
    assert len(a)==1000
    b=np.quantile(a,.95,axis=0,method='inverted_cdf')
    r=[key,np.median(a[:,0]),b[0],sum(a[:,0]<=700),round(b[2]),round(b[3]),round(b[4]),round(np.sort(a[:,1])[-50:].mean(),4),round(1e8-a[:,5].mean())]
    print(*r)
    w.writerow(r)
