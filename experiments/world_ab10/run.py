"""Paired simulated worlds. Optional argument points to an empty output folder."""
import csv
from pathlib import Path
import sys
import numpy as np

root=Path(__file__).parent
sizes=(128,256,512)
cols=['h1','h2','h3','h4','b2','b3','b4','hits']
i,j=np.triu_indices(512,1)
order=j.argsort(kind='stable')
i,j=i[order],j[order]
ends=[n*(n-1)//2 for n in sizes]


def draw(seed):
    rng=np.random.default_rng(seed)
    signs=rng.choice([-1.,1.],(512,4))
    noise=rng.normal(size=(512,16))
    hidden=np.column_stack([signs,np.sign(noise[:,4])])
    targets=np.column_stack([rng.choice([-1.,1.],512),hidden.cumprod(axis=1)])
    targets*=np.where(rng.random((512,1))<.9,1,-1)
    noise[:,:4]=signs+.35*noise[:,:4]
    q,r=np.linalg.qr(rng.normal(size=(16,16)))
    q*=np.sign(r.diagonal())
    return noise@q,targets,rng.random(3)


def evaluate(x,y):
    gram=x@x.T
    weights=(y[i]*y[j]).T.copy()
    g=gram[i,j]
    r=gram.diagonal()
    v=r[i]*r[j]
    g2=g*g
    g3=g*g2
    g4=g2*g2
    kernels=[g,g2-v/16,g3-g*v/6,g4-.3*g2*v+v*v/120,g2,g3,g4]
    for n,end in zip(sizes,ends):
        stats=[]
        for k in kernels:
            a=k[:end]
            stats.append(weights[:,:end]@a/np.linalg.norm(a))
        m=n//2
        k=(1+gram[:n,:m]/16)**4
        pred=k[m:]@np.linalg.solve(k[:m]+.1*np.eye(m),y[:m])
        hits=(np.where(pred>=0,1,-1)==y[m:n]).sum(0)
        yield np.column_stack([*stats,hits])


if __name__=='__main__':
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else root
    with (dest/'scores.csv').open('x') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['phase','seed','n','p','tie',*cols])
        for phase,start,num in [('cal',9100000,999),('test',9200000,1024)]:
            for seed in range(start,start+num):
                x,y,tie=draw(seed)
                for n,t,a in zip(sizes,tie,evaluate(x,y)):
                    assert np.isfinite(a).all()
                    for p,row in enumerate(a):
                        w.writerow([phase,seed,n,p,t,*row])
            print(phase,num,flush=True)
