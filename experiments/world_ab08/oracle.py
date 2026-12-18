"""Post-hoc positive control, access to the true orientation, no fit."""
import csv
from math import erf,sqrt
import numpy as np
from run import draw
from validate import root

with (root/'validation.csv').open() as stream:
    rows=list(csv.DictReader(stream))
cut=min(sorted(float(r['clean3']) for r in rows if r['phase']=='cal' and int(r['p'])==p)[69]
        for p in (1,2,3))
p4={int(r['seed']):float(r['clean3'])<cut for r in rows if r['phase']=='test' and r['p']=='4'}
totals=np.zeros((2,2),dtype=int)
with (root/'oracle.csv').open('w') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['seed','alert','correct','size'])
    for seed,flag in p4.items():
        # Recover the fixed, known rotation for this synthetic episode bank.
        g=np.random.default_rng(seed)
        g.choice([-1.,1.],(256,4))
        g.choice([-1.,1.],256)
        g.random(256)
        g.normal(size=(256,16))
        q,r=np.linalg.qr(g.normal(size=(16,16)))
        q*=np.sign(np.diag(r))
        _,z,y=list(draw(seed))[-1]
        pred=np.sign((z@q.T)[:,:4]).prod(1)
        hits=int((pred==y).sum())
        totals[int(flag)]+=[hits,len(y)]
        writer.writerow([seed,int(flag),hits,len(y)])
print('P4 known orientation accuracy',totals[:,0].sum()/totals[:,1].sum())
print('P4 theoretical accuracy',.5+.4*erf(1/(.35*sqrt(2)))**4)
print('P4 flagged correct, total',*totals[1])
