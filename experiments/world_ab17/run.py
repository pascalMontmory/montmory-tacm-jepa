"""AB-17 paired mini-JEPA trial. Run from repository root with PYTHONPATH=."""
import time
import csv
from pathlib import Path
import numpy as np
import torch
from torch.nn.functional import normalize
from experiments.world_ab16.run import MiniJEPA, episodes, corr, objective, evaluate, STEPS
from baselines.core import sig

ROOT=Path(__file__).parent
FIXED={'w15':.15,'w25':.25,'w35':.35,'w50':.5}
METHODS=['sig','sadl',*FIXED,'reactive','memory']


def control(method,c,state):
    if method in FIXED:
        return FIXED[method],c
    assert method in ('memory','reactive')
    state=.9*state+.1*c if method=='memory' else c
    return min(.5,max(0.,.25+1.5*(state-.49))),state


def step_loss(model,x,d,method,state):
    if method in ('sig','sadl'):
        loss,stats=objective(model,x,d,method)
        return loss,stats,0.,0.,0.
    _,z,p=model(x[:2])
    mse=(p-z[1]).square().mean()
    reg=.03*sig(z[0],d)
    c=corr(*z)
    value=c.detach().item()
    weight,state=control(method,value,state)
    term=weight*c
    zero=mse.new_zeros(())
    return mse+reg+term,torch.stack([mse,reg,zero,zero,term]).detach(),weight,state,value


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
        loss,stats,w,state,c=step_loss(model,x,d,method,state)
        loss.backward()
        grad=torch.nn.utils.clip_grad_norm_(model.parameters(),float('inf'),error_if_nonfinite=True)
        opt.step()
        rows.append([seed,method,step,loss.item(),*stats.tolist(),grad.item(),w,state,c])
    elapsed=time.perf_counter()-start
    np.savez_compressed(ROOT/f'{seed}_{method}.npz',**{k:v.detach().numpy() for k,v in model.state_dict().items()})
    return rows,dict(seed=seed,method=method,seconds=elapsed,**evaluate(model,seed))


if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    print(torch.__version__,np.__version__,flush=True)
    with (ROOT/'steps.csv').open('w') as f,(ROOT/'runs.csv').open('w') as r:
        trace=csv.writer(f,lineterminator='\n')
        trace.writerow('seed method step loss mse sig bridge active lag grad weight state observed'.split())
        writer=None
        for i in range(12):
            for m in range(8):
                rows,result=train(171000+i,METHODS[(m+i)%8])
                trace.writerows(rows)
                if writer is None:
                    writer=csv.DictWriter(r,fieldnames=result,lineterminator='\n')
                    writer.writeheader()
                writer.writerow(result)
                f.flush()
                r.flush()
                print(result['seed'],result['method'],result['h_future'],result['h_a'],flush=True)
