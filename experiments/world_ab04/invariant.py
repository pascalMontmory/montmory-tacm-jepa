import csv
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest
from run import good,bad,data,linear

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
records=defaultdict(list)
names=('first','second','max','ridge','linear_axis')
useful=good+('EX',)


def moment(z,y):
    # Squared Hilbert norm of the sum minus the diagonal.
    n=len(z)
    a=y@z
    b=z.T@(z*y[:,None])
    v=(z*z).sum(1)
    return np.array([a@a-v.sum(),(b*b).sum()-v@v])/(n*(n-1))


with (root/'invariant.csv').open('w',newline='') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['phase','seed','code','tie',*names])
    for phase,start,count in [('cal',8600000,399),('test',8700000,512)]:
        for seed in range(start,start+count):
            bank,y,noise,extra,tie=data(seed)
            g=np.random.default_rng([seed,271])
            q,r=np.linalg.qr(g.normal(size=(16,16)))
            q*=np.sign(np.diag(r))
            key=bank['E1'][:,0]
            bank['EX']=np.column_stack([key,key*bank['E2'][:,0]])
            for c in (useful if phase=='cal' else useful+bad):
                x=np.column_stack([bank[c]+.35*noise,extra])
                z=x@q
                u=moment(z,y)
                assert np.max(abs(u-moment(x,y)))<1e-10
                if seed%100==0:
                    gram=z@z.T
                    target=np.outer(y,y)
                    np.fill_diagonal(target,0)
                    assert np.max(abs(u-np.array([(gram*target).sum(),(gram**2*target).sum()])/16256))<1e-10
                a,b,t,v=z[:64],z[64:],y[:64],y[64:]
                vals=(*u,max(u[0],u[1]/8),(linear(a,t,b,v)+linear(b,v,a,t))/128,
                      np.max((a.T@t)*(b.T@v))/4096)
                writer.writerow([phase,seed,c,tie,*vals])
                for name,val in zip(names,vals):
                    records[phase,c,name].append((val,tie))

with (root/'invariant_summary.csv').open('w',newline='') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['calibration','method','code','cut','tie_cut','count','rate','lo','hi'])
    for family,cal in [('original',good),('extended',useful)]:
        for m in names:
            threshold=min(sorted(records['cal',c,m])[19] for c in cal)
            counts=[]
            for c in useful+bad:
                k=sum(score<threshold for score in records['test',c,m])
                ci=binomtest(k,512).proportion_ci(method='wilson')
                writer.writerow([family,m,c,*threshold,k,k/512,*ci])
                counts.append(k)
            print(family,m,*counts)
