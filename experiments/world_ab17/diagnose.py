"""Exploratory after looking at partial results. Uniform finite population."""
import csv
from itertools import product
from pathlib import Path
import numpy as np
from scipy.special import expit,ndtr

root=Path(__file__).parent
x=np.array(list(product([-1.,1.],repeat=4)))
rows=[]
for r in csv.DictReader((root/'runs.csv').open()):
    with np.load(root/(r['seed']+'_'+r['method']+'.npz')) as w:
        a=x@w['encoder.0.weight'].T+w['encoder.0.bias']
        h=(a*expit(a))@w['encoder.2.weight'].T+w['encoder.2.bias']
    h-=h.mean(0)
    sigma=.1*max(.001,h.std())
    # Optimal population least squares for clean bits from noisy H.
    coef=np.linalg.solve(h.T@h/16+sigma**2*np.eye(4),h.T@x/16)
    margin=x*(h@coef)
    sd=sigma*np.linalg.norm(coef,axis=0)
    acc=ndtr(np.divide(margin,sd,out=np.zeros_like(margin),where=sd>0)).mean(0)
    rows.append([r['seed'],r['method'],*acc])
assert len(rows)==96
with (root/'bits.csv').open('w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['seed','method','A1','A2','B1','B2'])
    out.writerows(rows)
for m in dict.fromkeys(r[1] for r in rows):
    print(m,np.mean([r[2:] for r in rows if r[1]==m],axis=0))
