"""AB-04. Run in this directory or pass an empty output directory."""
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.spatial.distance import cdist

good=('E2','E3','E3u','E3r')
bad=('E1','E4','E3m')
names=('median','fixed','soft','nn1','nn5','ridge')


def data(seed):
    g=np.random.default_rng(seed)
    a,b,ind=g.choice([-1.,1.],size=(3,128,2))
    y=b[:,0]*np.where(g.random(128)<.9,1,-1)
    z={'E1':a,'E2':b,'E3':(2*a+b)/np.sqrt(5),'E3r':(a+2*b)/np.sqrt(5),
       'E3u':np.column_stack([a[:,0],b[:,0]]),
       'E4':np.column_stack([a[:,0],a[:,1]*b[:,0]]),'E3m':(2*a+ind)/np.sqrt(5)}
    return z,y,g.normal(size=(128,2)),g.normal(size=(128,14)),g.random()


def linear(x,y,u,v):
    mean=x.mean(0)
    xc=x-mean
    beta=np.linalg.solve(xc.T@xc+np.eye(x.shape[1]),xc.T@y)
    return int(np.sum(np.where((u-mean)@beta+y.mean()>=0,1,-1)==v))


def scores(z,y):
    h=len(y)//2
    x,u=z[:h],z[h:]
    t,v=y[:h],y[h:]
    d=cdist(x,u)
    pair=t[:,None]*v
    km=np.exp(-.5*(d/np.median(d))**2)
    logk=-2*d**2
    k=np.exp(logk)
    def soft(axis):
        w=np.exp(logk-logk.max(axis=axis,keepdims=True))
        return np.mean((pair*w).sum(axis=axis)/w.sum(axis=axis))
    def nn(dist,tr,test):
        ids=np.argpartition(dist,4,axis=1)[:,:5]
        return (int((tr[dist.argmin(1)]==test).sum()),
                int((np.sign(tr[ids].sum(1))==test).sum()))
    a,b=nn(d.T,t,v)
    c,e=nn(d,v,t)
    return [(km*pair).mean(),(k*pair).mean(),(soft(0)+soft(1))/2,
            (a+c)/len(y),(b+e)/len(y),(linear(x,t,u,v)+linear(u,v,x,t))/len(y),b]


def run(path):
    with (path/'scores.csv').open('w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['phase','seed','n','dim','sigma','code','tie',*names,'heldout_hits'])
        for phase,start,count in [('cal',8100000,399),('test',8200000,512)]:
            for seed in range(start,start+count):
                bank,y,noise,extra,tie=data(seed)
                for code in (good if phase=='cal' else good+bad):
                    for sigma in (.05,.35):
                        z=np.column_stack([bank[code]+sigma*noise,extra])
                        for dim in (2,16):
                            for n in (32,128):
                                vals=scores(z[:n,:dim],y[:n])
                                assert np.isfinite(vals).all()
                                writer.writerow([phase,seed,n,dim,sigma,code,tie,*vals])
            print(phase,count,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
