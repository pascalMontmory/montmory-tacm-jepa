"""Check 12 held-out seeds via explicit feature maps and direct primal ridge."""
import csv
from collections import Counter
import numpy as np
from scipy.spatial.distance import cdist
from validate import root,data,methods

def fold(x,y):
    a=x[:64]
    b=x[64:]
    t,v=y[:64],y[64:]
    lm=np.column_stack([np.ones(len(x)),x])
    pen=np.diag([0]+[1]*16)
    pred=lm[64:]@np.linalg.solve(lm[:64].T@lm[:64]+pen,lm[:64].T@t)
    nn=t[cdist(b,a).argsort(1)[:,:5]].sum(1)
    phi=np.column_stack([np.ones(len(x)),x/np.sqrt(8),np.einsum('ij,ik->ijk',x,x).reshape(128,-1)/16])
    coef=np.linalg.solve(phi[:64].T@phi[:64]+.1*np.eye(phi.shape[1]),phi[:64].T@t)
    return np.array([np.sum(np.where(s>=0,1,-1)==v) for s in [pred,nn,phi[64:]@coef]])

def u(x,y):
    norm=(x*x).sum(1)
    return ((x.T@y)@(x.T@y)-norm.sum())/(128*127)

counts=Counter()
with (root/'validation.csv').open() as stream:
    for row in csv.DictReader(stream):
        seed=int(row['seed'])
        if seed%10000>=6:
            continue
        bank,y,noise,extra,tie=data(seed)
        key=bank['E1'][:,0]
        bank['EX']=np.column_stack([key,key*bank['E2'][:,0]])
        # All quantities are invariant to the shared rotation.
        z=np.column_stack([bank[row['code']]+.35*noise,extra])
        first=u(z,y)
        second=u(np.einsum('ij,ik->ijk',z,z).reshape(128,-1),y)
        probes=(fold(z,y)+fold(z[::-1],y[::-1]))/128
        poly=(y.sum()**2-128)/16256+first/8+second/256
        actual=[max(first,second/8),*probes,poly]
        np.testing.assert_allclose(actual,[float(row[m]) for m in methods],rtol=0,atol=1e-10)
        counts[row['phase']]+=1
assert counts=={'cal':30,'test':48}
print('Verified all five scores for',counts)
