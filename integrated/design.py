from engineering import *
robust={str(y):dict(H=12*y) for y in [77,78,79,80,81,82,85,90]}
robust.update({'power125':dict(grid=125),'loss5':dict(L=.05,d=200),'growth8':dict(growth=.08),'slow90':dict(growth=.08,H=1080),'shared':dict(split=False),'repeat':dict(seed=323),'stress90':dict(H=1080,L=.05,d=200,stop=4,down=.05,loss=.002,dv=3200),'mass30':dict(dry=30)})
if __name__=='__main__': output({k:{'H':960,'dv':2600,'reserve':.05,'oxygen':.35,**v} for k,v in robust.items()},'design.csv')
