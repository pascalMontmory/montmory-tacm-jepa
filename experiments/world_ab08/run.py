import csv
import sys
from pathlib import Path
import numpy as np

names='u1 u2 u3 h3 old raw3 clean3 rbf poly'.split()


def draw(seed):
    g=np.random.default_rng(seed)
    signs=g.choice([-1.,1.],(256,4))
    b=g.choice([-1.,1.],256)
    y=b*np.where(g.random(256)<.9,1,-1)
    noise=g.normal(size=(256,16))
    noise[:,:4]*=.35
    q,r=np.linalg.qr(g.normal(size=(16,16)))
    q*=np.sign(np.diag(r))
    for p in range(5):
        x=signs.copy()
        if p:
            x[:,p-1]=b*signs[:,:p-1].prod(1)
            assert np.array_equal(x[:,:p].prod(1),b)
        z=noise.copy()
        z[:,:4]+=x
        yield p,z@q,y


def score(x,y):
    # Strict upper triangle, each unordered pair once.
    i,j=np.triu_indices(256,1)
    g=(x@x.T)[i,j]
    r=(x*x).sum(1)
    w=y[i]*y[j]
    g2=g*g
    g3=g*g2
    vals=[w*g,w*g2,w*g3,w*(g3-g*r[i]*r[j]/6),
          w*np.exp((2*g-r[i]-r[j])/32),w*(1+g/16)**3]
    for n in (128,256):
        a,b,c,h,f,k=[v[j<n].mean() if n==128 else v.mean() for v in vals]
        old=max(a,b/8)
        yield n,[a,b,c,h,old,max(old,c/48),max(old,h/48),f,k]


if __name__=='__main__':
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
    with (dest/'scores.csv').open('x') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['phase','seed','p','n',*names])
        for phase,start,count in [('cal',8800000,999),('test',8900000,1024)]:
            for seed in range(start,start+count):
                for p,x,y in draw(seed):
                    for n,v in score(x,y):
                        writer.writerow([phase,seed,p,n,*v])
            print(phase,count,flush=True)
