import engineering as e, sensitivity as s, design as d, csv
for cases,file in [(e.cases,'engineering.csv'),({k:{'H':960,**v} for k,v in s.extra.items()},'sensitivity.csv'),({k:{'H':960,'dv':2600,'reserve':.05,'oxygen':.35,**v} for k,v in d.robust.items()},'design.csv')]:
    rows=list(csv.reader(open(file)))[1:]
    assert len(rows)==len(cases)
    for (k,v),row in zip(cases.items(),rows):
        result=[k]+list(map(str,e.trial(**v)))
        assert result==row,(result,row)
    print(file,len(rows),'rows match',flush=True)
