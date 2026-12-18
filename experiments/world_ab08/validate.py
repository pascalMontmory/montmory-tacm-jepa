from pathlib import Path
import csv
import numpy as np
from run import draw

methods=('old','raw3','clean3','rbf','poly')
root=Path(__file__).parent
ii,jj=np.triu_indices(256,1)


def compute(x,y):
    i,j=ii,jj
    g=(x@x.T)[i,j]
    r=(x*x).sum(1)
    w=(y[i]*y[j])/len(i)
    a=w@g
    b=w@(g*g)
    c=w@(g*g*g)
    h=c-w@(g*r[i]*r[j])/6
    m=max(a,b/8)
    return m,max(m,c/48),max(m,h/48),w@np.exp((2*g-r[i]-r[j])/32),w@((1+g/16)**3)


if __name__=='__main__':
    with (root/'validation.csv').open('x') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['phase','seed','p',*methods])
        for phase,start,k in [('cal',9000000,1999),('test',9010000,2048)]:
            for seed in range(start,start+k):
                for p,x,y in draw(seed):
                    if phase=='cal' and p in (0,4): continue
                    writer.writerow([phase,seed,p,*compute(x,y)])
            print(phase,k,flush=True)
