"""Independent CSV audit. Run from repository root with Python 3, no dependencies."""
import csv
import math
from collections import defaultdict
from statistics import mean

def rows(name):
    with open('results/' + name + '.csv', newline='') as f:
        yield from csv.DictReader(f)

def key(r):
    return tuple(int(r[q]) for q in ('n','d','k')) + (r['method'],)

groups = defaultdict(dict)
for r in rows('raw'):
    g = groups[key(r),r['family']]
    i = int(r['seed'])
    assert i not in g
    g[i] = float(r['score'])
traces = defaultdict(dict)
for r in rows('trajectory'):
    for method in ('energy','sadl','exc','sig','moment','ema','markov'):
        g = traces[method,r['family'],int(r['seed'])]
        step = int(r['step'])
        assert step not in g
        g[step] = float(r[method])
for (m,f,i),trace in traces.items():
    assert set(trace) == set(range(10))
    groups[(m,),f][i] = max(trace.values())

hits = {}
limits = {}
for (method,family),samples in groups.items():
    assert all(map(math.isfinite,samples.values()))
    if family == 'cal':
        assert set(samples) == set(range(10000,10199))
        limits[method] = sorted(samples.values())[189]
    else:
        assert set(samples) == set(range(20000,20100))
for (method,family),samples in groups.items():
    if family not in ('cal','fixed'):
        hits[method,family] = {i for i,x in samples.items() if x > limits[method]}

checked = set()
for table in ('power','alarms'):
    for r in rows(table):
        m = key(r) if table == 'power' else (r['method'],)
        k = m,r['family']
        assert k not in checked and float(r['threshold']) == limits[m]
        assert float(r['rate']) == len(hits[k])/100
        checked.add(k)
assert checked == hits.keys() and len(checked)==710
print('Rates checked:',len(checked))

with open('results/run.log') as f:
    target = {tuple(map(int,l.split()[:3])):float(l.split()[-1]) for l in f}
rmse = {m: math.sqrt(mean((v-target[m[:3]])**2 for v in x.values()))
        for (m,f),x in groups.items() if f=='fixed'}
assert len(rmse)==45
assert {key(r) for r in rows('errors')} == rmse.keys()
for r in rows('errors'):
    assert math.isclose(rmse[key(r)],float(r['rmse']),rel_tol=1e-12)
for k in sorted(target):
    a,b = (rmse[k+(m,)] for m in ['pcg','control'])
    print(k,a,b,'reduction',1-b/a)
for setting,first,second,fam in [((64,16,8),'adaptive','memory','scale'),
                                  ((),'sadl','energy','ramp')]:
    a,b = (setting+(m,) for m in (first,second))
    for m in (a,b):
        print(m,'null',len(hits[m,'null']),fam,len(hits[m,fam]))
    x,y = hits[a,fam],hits[b,fam]
    v,w = len(x-y),len(y-x)
    p = min(1,2*sum(math.comb(v+w,i) for i in range(min(v,w)+1))/2**(v+w))
    print(first,'minus',second,'pp',v-w,'discordant',v,w,'McNemar exact two-sided',p)
