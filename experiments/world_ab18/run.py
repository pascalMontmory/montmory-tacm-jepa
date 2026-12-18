"""AB-18. Execute from repo root with PYTHONPATH=."""
import time
import csv
from pathlib import Path
import numpy as np
import torch
from torch.nn.functional import normalize
from experiments.world_ab17.run import MiniJEPA, episodes, step_loss, evaluate, STEPS
from baselines.core import sig

ROOT=Path(__file__).parent
METHODS=['sig','sadl','memory','iso','mean1','spec1','mean12','spec12']


def lag_matrix(a,b):
    # Inputs are column centered. Both orientations share the same scale.
    n=len(a)
    v=(a.T@a+b.T@b)/(2*n)+.01*torch.eye(4,dtype=a.dtype,device=a.device)
    cross=(a.T@b+b.T@a)/(2*n)
    l=torch.linalg.cholesky(v)
    y=torch.linalg.solve_triangular(l,cross,upper=False)
    r=torch.linalg.solve_triangular(l,y.T,upper=False)
    return (r+r.T)/2


def penalty(r,spectral,j):
    if spectral:
        target=r.new_tensor([0,0,.98,.98] if j==1 else [.8,.8,.9604,.9604])
        return 2*(torch.linalg.eigvalsh(r)-target).square().mean()
    return 2*(r.diagonal().mean()-(.49 if j==1 else .8802))**2


def loss18(model,x,d,method,state):
    if method in METHODS[:3]:
        loss,stats,_,state,_=step_loss(model,x,d,method,state)
        return loss,[stats[0],stats[1],stats[2],stats[4],0.,0.,0.],state
    assert method in METHODS
    _,z,p=model(x[:3 if method.endswith('12') else 2])
    mse=(p-z[1]).square().mean()
    reg=.03*sig(z[0],d)
    u=z-z.mean(1,keepdim=True)
    iso=(u[0].T@u[0]/len(u[0])-torch.eye(4)).square().sum()/4
    first=second=0.
    if method!='iso':
        first=penalty(lag_matrix(u[0],u[1]),method.startswith('spec'),1)
    if method.endswith('12'):
        second=penalty(lag_matrix(u[0],u[2]),method.startswith('spec'),2)
    return mse+reg+iso+first+second,[mse,reg,0.,0.,iso,first,second],state


def train(seed,method):
    torch.manual_seed(seed)
    model=MiniJEPA()
    opt=torch.optim.Adam(model.parameters(),lr=.003)
    g=torch.Generator().manual_seed(seed+50000)
    state=.49
    start=time.perf_counter()
    rows=[]
    for step in range(1,STEPS+1):
        x=episodes(g,128)
        d=normalize(torch.randn((16,4),generator=g))
        opt.zero_grad(set_to_none=True)
        loss,stats,state=loss18(model,x,d,method,state)
        loss.backward()
        grad=torch.nn.utils.clip_grad_norm_(model.parameters(),float('inf'),error_if_nonfinite=True)
        opt.step()
        rows.append([seed,method,step,loss.item(),*[float(t.detach()) if torch.is_tensor(t) else t for t in stats],grad.item()])
    elapsed=time.perf_counter()-start
    np.savez_compressed(ROOT/f'{seed}_{method}.npz',**{k:v.detach().numpy() for k,v in model.state_dict().items()})
    return rows,dict(seed=seed,method=method,seconds=elapsed,**evaluate(model,seed))


if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    print(torch.__version__,np.__version__,flush=True)
    with (ROOT/'steps.csv').open('w') as f,(ROOT/'runs.csv').open('w') as r:
        trace=csv.writer(f,lineterminator='\n')
        trace.writerow('seed method step loss mse sig bridge feedback iso lag1 lag2 grad'.split())
        writer=None
        for i in range(12):
            for m in range(8):
                rows,result=train(181000+i,METHODS[(m+i)%8])
                trace.writerows(rows)
                if writer is None:
                    writer=csv.DictWriter(r,fieldnames=result,lineterminator='\n')
                    writer.writeheader()
                writer.writerow(result)
                f.flush()
                r.flush()
                print(result['seed'],result['method'],result['h_future'],result['h_a'],flush=True)
