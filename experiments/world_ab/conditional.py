"""Exploratory finite-alphabet diagnostic with delayed outcome labels."""
from pathlib import Path
import csv
import numpy as np
from run import codes, NAMES

base=Path(__file__).parent


def audit(x,y,m):
    _,index=np.unique(x,axis=0,return_inverse=True)
    index=index.reshape(-1)
    n=len(x)//2
    left=np.bincount(index[:n],weights=y[:n],minlength=m)
    right=np.bincount(index[n:],weights=y[n:],minlength=m)
    score=m*(left@right)/(n*n)
    acc=np.mean(np.where(left[index[n:]]>=0,1,-1)==y[n:])
    return score,acc


with (base/'conditional.csv').open('w') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['seed','n','encoder','cross','accuracy'])
    for seed in range(7600000,7600512):
        rng=np.random.default_rng(seed)
        a,b=rng.choice([-1,1],(2,512,2))
        y=b[:,0]*np.where(rng.random(512)<.9,1,-1)
        for name,x in zip(NAMES,codes(a,b)):
            for n in (32,128,512):
                m=16 if name in ('E3','E3r') else 4
                writer.writerow([seed,n,name,*audit(x[:n],y[:n],m)])
with (base/'conditional.csv').open() as stream:
    rows=list(csv.DictReader(stream))
for n in (32,128,512):
    for name in NAMES:
        sub=[r for r in rows if r['encoder']==name and int(r['n'])==n]
        assert len(sub)==512
        print(n,name,round(np.mean([float(r['cross']) for r in sub]),4),
              sum(float(r['cross'])<.32 for r in sub),
              sum(float(r['accuracy'])<.70 for r in sub))
