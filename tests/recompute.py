import csv,math,statistics
from collections import defaultdict
import numpy as np
from experiments.bank import batch

t=np.linspace(-3,3,33)
ref=np.exp(-t*t/2)
b=np.trapezoid(t*t*ref**3,t)
data=defaultdict(list)
with open('results/paired.csv') as stream:
    for row in csv.DictReader(stream):
        f=row['family']
        seed=int(row['seed'])
        x=batch(seed,64,16,f,.9)
        values=[]
        for delta in [1000000,2000000]:
            a=np.random.Generator(np.random.PCG64(seed+delta)).normal(size=(8,16))
            a=a/np.sqrt((a*a).sum(1))[:,None]
            ecf=np.exp(1j*np.einsum('ij,kj,l->ikl',x,a,t)).mean(0)
            values.append(64*np.trapezoid(abs(ecf-ref)**2*ref,t).mean())
            if delta==1000000:
                m=x.mean(0)
                c=64*b*((a@m)@(a@m)/8-m@m/16)
        raw,r=values
        assert np.allclose([raw,raw-c,r],[float(row[k]) for k in ('raw','corrected','reference')],atol=1e-10,rtol=0)
        data[f].append((raw-r,c,c/max(1,m@m)))
for f,rows in data.items():
    assert len(rows)==2048
    u,v,z=zip(*rows)
    def gain(ctrl):
        return 2*math.fsum(y*(2*x-y) for x,y in zip(u,ctrl))/math.fsum(x*x for x in u)
    print(f,'original',gain(v),'capped',gain(z))
print('Gaussian null expectation',np.trapezoid((1-ref**2)*ref,t))
