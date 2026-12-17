import csv
from scipy.stats import binomtest
with open('results/budget.csv') as file:
    rows=list(csv.DictReader(file))
for f in ('null','offset','scale','heavy'):
    hits=[]
    for m in ['0','1']:
        limits=sorted(float(r['stat']) for r in rows if r['method']==m and r['family']=='cal')
        assert len(limits)==999
        trials={r['seed']:float(r['stat'])>limits[949] for r in rows if r['method']==m and r['family']==f}
        assert len(trials)==500
        hits.append({s for s,v in trials.items() if v})
        n=len(hits[-1])
        print(f,m,n,binomtest(n,500).proportion_ci(method='wilson'))
    x,y=hits
    print('paired discordant',len(x-y),len(y-x))
