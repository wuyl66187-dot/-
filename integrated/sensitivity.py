from engineering import *
extra={'76':dict(H=912),'77':dict(H=924),'78':dict(H=936),'growth5':dict(growth=.05),'growth8':dict(growth=.08),'growth12':dict(growth=.12),'growth15':dict(growth=.15),'grid150':dict(grid=150),'grid125':dict(grid=125),'dv2600':dict(dv=2600),'dv3200':dict(dv=3200),'stress':dict(L=.05,d=200,stop=4,down=.05,loss=.002),'slow100':dict(H=1200,growth=.05),'stress90':dict(H=1080,L=.05,d=200,stop=4,down=.05,loss=.002,dv=2600),'repeat':dict(seed=323)}
if __name__=='__main__':output({k:{'H':960,**v} for k,v in extra.items()},'sensitivity.csv')
