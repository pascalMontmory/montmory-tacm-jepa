"""Reserved seed run, independent direct Gram formulation of U moments."""
from pathlib import Path
import csv
import numpy as np
from run import data,good,bad,linear

root=Path(__file__).parent
useful=good+('EX',)
methods=('combined','ridge','nn5','poly_ridge','poly_moment')


def hits(a,t,b,v,k):
    idx=np.argpartition(((a[:,None]-b[None])**2).sum(2),4,axis=0)[:5]
    nn=(np.sign(t[idx].sum(0))==v).sum()
    pred=k[64:,:64]@np.linalg.solve(k[:64,:64]+.1*np.eye(64),t)
    return np.array([linear(a,t,b,v),nn,(np.where(pred>=0,1,-1)==v).sum()])


def evaluate(x,y):
    gram=x@x.T
    weights=np.outer(y,y)
    np.fill_diagonal(weights,0)
    kernel=(1+gram/16)**2
    first=(weights*gram).sum()/16256
    second=(weights*gram**2).sum()/16256
    poly=(weights*kernel).sum()/16256
    a,b,u,v=x[:64],x[64:],y[:64],y[64:]
    swap=np.roll(kernel,(64,64),axis=(0,1))
    probes=(hits(a,u,b,v,kernel)+hits(b,v,a,u,swap))/128
    return (max(first,second/8),*probes,poly)


if __name__=='__main__':
    with (root/'validation.csv').open('x',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['phase','seed','code','tie',*methods])
        for phase,start,count in [('cal',8300000,1999),('test',8310000,2048)]:
            for seed in range(start,start+count):
                bank,y,noise,extra,tie=data(seed)
                key=bank['E1'][:,0]
                bank['EX']=np.column_stack([key,key*bank['E2'][:,0]])
                g=np.random.default_rng([seed,271])
                q,r=np.linalg.qr(g.normal(size=(16,16)))
                q*=np.sign(np.diag(r))
                for c in (useful if phase=='cal' else useful+bad):
                    z=np.column_stack([bank[c]+.35*noise,extra])@q
                    writer.writerow([phase,seed,c,tie,*evaluate(z,y)])
            print(phase,count,flush=True)
