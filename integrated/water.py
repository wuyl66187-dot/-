from engineering import storage
for d in [100,200]:
    for loss in [0,.01,.05,.10]:
        stock, water, loads = storage(loss,d)
        q=water*(1-loss)-2000
        for day in range(365):
            q=q*(1-loss)**(1/365)-d
        assert abs(q-60*d)<1e-5
        print(d,loss,stock,water,loads,q)
