"""Exploratory paired time matching with fixed, locally tuned K."""
import csv,time,tracemalloc
from baselines.core import *
from experiments.bank import batch

def measure(x,k,seed,ctrl):
    a=np.random.default_rng(seed).normal(size=(k,16))
    a/=np.linalg.norm(a,axis=1,keepdims=True)
    y=x@a.T
    stat=score(y).mean()
    if ctrl:
        mu=x.mean(0)
        stat-=64*beta*((y.mean(0)**2).mean()-mu@mu/16)/max(1.,mu@mu)
    return stat


with open('results/budget.csv','w') as stream:
    out=csv.writer(stream)
    out.writerow('family seed method k stat us'.split())
    rng=np.random.default_rng(83)
    for f in ('cal','null','offset','scale','heavy'):
        for i in range(999 if f=='cal' else 500):
            seed=(610000 if f=='cal' else 620000)+i
            x=batch(seed,64,16,f,.9)
            for ctrl in rng.permutation(2):
                k=15 if ctrl else 16
                start=time.perf_counter_ns()
                value=measure(x,k,seed+10000,int(ctrl))
                out.writerow([f,seed,int(ctrl),k,value,(time.perf_counter_ns()-start)/1000])
for ctrl in (0,1):
    tracemalloc.start()
    measure(x,16-ctrl,1,ctrl)
    peak=tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    with open('results/budget.csv') as stream:
        obs=[r for r in csv.DictReader(stream) if int(r['method'])==ctrl]
    print('control',ctrl,'us',np.median([float(r['us']) for r in obs]),'peak traced bytes',peak)
    threshold=sorted(float(r['stat']) for r in obs if r['family']=='cal')[949]
    for f in ('null','offset','scale','heavy'):
        print(f,sum(float(r['stat'])>threshold for r in obs if r['family']==f),'/500')
