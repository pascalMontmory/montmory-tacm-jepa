"""Independent explicit 16³ tensor calculation for a subset of seeds."""
from pathlib import Path
import numpy as np
import csv
from scipy.spatial.distance import cdist
from run import draw,names
from validate import methods

root=Path(__file__).parent


def explicit(x,y):
    n,d=x.shape
    def offdiag(v):
        a=v.reshape(n,-1)
        z=y@a
        return (z@z-(a*a).sum())/(n*(n-1))
    v=x[:,:,None]*x[:,None,:]
    u1=offdiag(x)
    u2=offdiag(v)
    t=v[:,:,:,None]*x[:,None,None,:]
    u3=offdiag(t)
    tr=np.trace(t,axis1=1,axis2=2)/(d+2)
    sub=np.einsum('ij,nk->nijk',np.eye(d),tr)
    t-=sub+sub.transpose(0,1,3,2)+sub.transpose(0,3,1,2)
    assert np.abs(np.trace(t,axis1=1,axis2=2)).max()<1e-10
    h=offdiag(t)
    old=max(u1,u2/8)
    w=np.outer(y,y)
    np.fill_diagonal(w,0)
    rbf=(w*np.exp(-cdist(x,x,'sqeuclidean')/32)).sum()/(n*(n-1))
    poly=w.mean()*n/(n-1)+3*u1/d+3*u2/d**2+u3/d**3
    return dict(zip(names,(u1,u2,u3,h,old,max(old,u3/48),max(old,h/48),rbf,poly)))


for filename,cols,expected in [('scores.csv',names,40),('validation.csv',methods,16)]:
    errors=[]
    with (root/filename).open() as stream:
        for r in csv.DictReader(stream):
            s=int(r['seed'])
            if s%10000>=2: continue
            n,p=int(r.get('n',256)),int(r['p'])
            _,x,y=list(draw(s))[p]
            ref=explicit(x[:n],y[:n])
            errors.append(max(abs(ref[c]-float(r[c])) for c in cols))
    assert len(errors)==expected and max(errors)<1e-10
    print(filename,len(errors),max(errors))
