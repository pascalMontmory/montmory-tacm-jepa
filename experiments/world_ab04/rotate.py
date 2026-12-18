import csv
import sys
from pathlib import Path
import numpy as np
from run import good,bad,data,scores

names=('soft','ridge','axis','linear_axis','sphere')


def axes(z,y):
    # Gaussian kernel between scalar projections, separately per axis.
    v=z[:64].T[:,:,None]-z[64:].T[:,None,:]
    np.square(v,out=v)
    v*=-2
    np.exp(v,out=v)
    return (v@y[64:]@y[:64]).max()/4096


def compute(z,y,directions):
    base=scores(z,y)
    lin=(z[:64].T@y[:64])*(z[64:].T@y[64:])/4096
    return base[2],base[5],axes(z,y),lin.max(),axes(z@directions,y)


def run(root):
    with (root/'rotated.csv').open('w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['phase','seed','frame','code','tie',*names])
        for phase,start,count in [('cal',8400000,399),('test',8500000,512)]:
            for seed in range(start,start+count):
                bank,y,noise,extra,tie=data(seed)
                gen=np.random.default_rng([seed,271])
                q,r=np.linalg.qr(gen.normal(size=(16,16)))
                q*=np.sign(np.diag(r))
                directions=gen.normal(size=(16,32))
                directions/=np.linalg.norm(directions,axis=0)
                for c in (good if phase=='cal' else good+bad):
                    z=np.column_stack([bank[c]+.35*noise,extra])
                    left=compute(z,y,directions)
                    right=compute(z@q,y,directions)
                    assert max(abs(left[i]-right[i]) for i in [0,1])<1e-10
                    for frame,val in [('original',left),('rotated',right)]:
                        writer.writerow([phase,seed,frame,c,tie,*val])
            print(phase,count,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
