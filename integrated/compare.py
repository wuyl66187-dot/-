import numpy as np,csv
from collections import defaultdict
x=np.loadtxt('renewal.csv',delimiter=',',skiprows=1)
for stop in np.unique(x[:,0]):
 z=x[x[:,0]==stop]
 print(stop,np.quantile(z[:,[2,3,4,6]],[.5,.95],axis=0,method='inverted_cdf'),sum(z[:,4]<=600),sum(z[:,4]<=668))
