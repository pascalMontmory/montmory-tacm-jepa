import csv
from experiments.bank import batch
from baselines.core import *

with open('results/paired.csv','w') as stream:
    writer=csv.writer(stream)
    writer.writerow('family seed raw corrected reference'.split())
    for i,f in enumerate(['null','offset','heavy','scale']):
        rows=[]
        for j in range(2048):
            seed=910000+i*10000+j
            x=batch(seed,64,16,f,.9)
            draws=[]
            for delta in [1000000,2000000]:
                a=np.random.default_rng(seed+delta).normal(size=(8,16))
                y=x@(a/np.linalg.norm(a,axis=1,keepdims=True)).T
                draws.append(score(y).mean())
                if delta==1000000:
                    r=draws[0]-64*beta*(np.mean(y.mean(0)**2)-np.mean(x.mean(0)**2))
            writer.writerow([f,seed,draws[0],r,draws[1]])
            rows.append([draws[0],r,draws[1]])
        a,b,ref=np.array(rows).T
        base=(a-ref)**2/2
        gain=(a-ref)**2-(b-ref)**2
        boot=np.random.default_rng(571)
        ratios=[]
        for _ in range(100):
            idx=boot.integers(2048,size=(100,2048))
            ratios.extend(gain[idx].mean(1)/base[idx].mean(1))
        print(f,base.mean(),gain.mean()/base.mean(),np.quantile(ratios,.0125),int((b<0).sum()),flush=True)
