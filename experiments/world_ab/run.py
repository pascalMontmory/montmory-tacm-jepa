"""Run from repository root with PYTHONPATH=. and the pinned public dependencies."""
import csv
from pathlib import Path
import numpy as np
import torch
from baselines.core import sadl, sig
from regularizers.moments import moment, radial, spectral

HERE=Path(__file__).parent
NAMES=('E1','E2','E3','E3u','E4','E3r')
METRICS='mse augmented acc linear next moment spectral radial sig sadl delayed insensitive signed'.split()


def codes(a,b):
    return (a,b,(2*a+b)/np.sqrt(5),np.column_stack((a[:,0],b[:,0])),
            np.column_stack((a[:,0],a[:,1]*b[:,0])),(a+2*b)/np.sqrt(5))


def draw(seed):
    g=np.random.default_rng(seed)
    def sign(p=.5):
        return np.where(g.random((2304,2))<p,1.,-1.)
    a,b=sign(),sign()
    a1,b1=a*sign(.99),sign()
    a2,b2=a1*sign(.99),b*sign(.9)
    flip=b.copy()
    flip[:,0]*=-1
    directions=g.normal(size=(16,2))
    directions/=np.linalg.norm(directions,axis=1,keepdims=True)
    return (codes(a,b),codes(a1,b1),codes(a2,b2),codes(a,flip),
            b[:,0],b1[:,0],b2[:,0],torch.tensor(directions,dtype=torch.float32))


def evaluate(z,z1,z2,flip,bit,y1,y2,directions):
    train=slice(0,2048)
    test=slice(2048,None)
    # A saturated categorical predictor and two majority readouts.
    values=np.unique(z[train],axis=0)
    assert len(values) in (4,16)
    def index(x):
        match=(x[:,None,:]==values[None,:,:]).all(-1)
        assert np.all(match.sum(1)==1)
        return match.argmax(1)
    ids=index(z[train])
    target=np.column_stack((z1,y2,y1))[train]
    table=np.array([target[ids==i].mean(0) for i in range(len(values))])
    pred=table[index(z[test])]
    mse=np.mean((pred[:,:2]-z1[test])**2)
    read=lambda v: np.where(v>=0,1,-1)
    decision=read(pred[:,2])
    acc=np.mean(decision==y2[test])
    next_acc=np.mean(read(pred[:,3])==y1[test])
    design=np.column_stack((z,np.ones(len(z))))
    coef=np.linalg.lstsq(design[train],y2[train],rcond=None)[0]
    linear=np.mean(read(design[test]@coef)==y2[test])
    x=z[test]
    h=torch.tensor(x,dtype=torch.float32)
    d=float(sig(h,directions))
    s=float(sadl(directions)(h[:,None],h[None])['rvp_loss'])
    lag1=(x*z1[test]).mean(0)
    lag2=(x*z2[test]).mean(0)
    delayed=-np.max(abs(lag2-lag1**2))
    insensitive=np.mean(np.all(x==flip[test],axis=1))
    other=read(table[index(flip[test]),2])
    signed=1-np.mean((decision==bit[test]) & (other==-bit[test]))
    return [mse,mse+.03*d,acc,linear,next_acc,float(moment(h)),float(spectral(h)),
            float(radial(h)),d,s,delayed,insensitive,signed]


if __name__=='__main__':
    with (HERE/'raw.csv').open('w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['phase','seed','encoder',*METRICS])
        for phase,start,n in [('cal',7100000,399),('test',7200000,256)]:
            for seed in range(start,start+n):
                z,z1,z2,flip,*rest=draw(seed)
                for i,name in enumerate(NAMES):
                    if phase=='cal' and name!='E3u':
                        continue
                    v=evaluate(z[i],z1[i],z2[i],flip[i],*rest)
                    assert np.isfinite(v).all()
                    writer.writerow([phase,seed,name,*v])
            print(phase,n,'complete',flush=True)
