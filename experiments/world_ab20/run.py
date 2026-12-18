"""AB-20. Launch at repository root with PYTHONPATH=."""
from contextlib import ExitStack
from pathlib import Path
import csv
import time
import numpy as np
import torch
from torch import nn
from torch.nn.functional import normalize
from experiments.world_ab16.run import MiniJEPA, objective
from experiments.world_ab19.run import anchor_loss

ROOT=Path(__file__).parent
METHODS=['sig','sadl','simple_random','anchor_random','simple_active','anchor_active']


def signs(n):
    return 2*((torch.arange(2**n)[:,None]>>torch.arange(n))%2).float()-1


def split(seed):
    g=torch.Generator().manual_seed(seed+300000)
    contexts=signs(10)[torch.randperm(1024,generator=g)]
    states=torch.cat([signs(4).repeat(1024,1),contexts.repeat_interleave(16,0)],1)
    pool=torch.randperm(8192,generator=g)[:1024].view(4,256)
    return states[:8192],states[8192:],pool


def episode(x,g):
    v=x[torch.randint(len(x),(2,128),generator=g)].clone()
    v[1,:,:2]=v[0,:,:2]*((torch.rand((128,2),generator=g)<.99)*2-1)
    return v


def labels(seed,wave,ids,selected):
    flip=torch.rand(256,generator=torch.Generator().manual_seed(seed+400000+wave*20000))[ids]<.1
    return ((selected[:,2]>0)^flip).float()


def choose(logits,active,wave):
    if active and wave:
        return torch.argsort(logits.abs(),stable=True)[:16]
    return torch.arange(16)


@torch.no_grad()
def direct(model,head,x):
    pred=head(model.encoder(x)).flatten()>=0
    return .1+.8*(pred==(x[:,2]>0)).double().mean().item()


def train(seed,method,writers):
    torch.manual_seed(seed)
    model=MiniJEPA()
    model.encoder[0]=nn.Linear(14,32)
    anchored=method not in ('sig','sadl')
    head=nn.Linear(4,1)
    params=list(model.parameters())+(list(head.parameters()) if anchored else [])
    opt=torch.optim.Adam(params,lr=.003)
    train_x,test_x,pool=split(seed)
    gen=torch.Generator().manual_seed(seed+50000)
    obs=torch.empty(0,14)
    target=torch.empty(0)
    start=time.perf_counter()
    eval_time=0.
    trace=[]
    for i in range(300):
        wave=i//75
        if anchored and i%75==0:
            with torch.no_grad():
                candidates=train_x[pool[wave]]
                logits=head(model.encoder(candidates)).flatten()
                ids=choose(logits,method.endswith('active'),wave)
                picked=candidates[ids]
                y=labels(seed,wave,ids,picked)
                obs=torch.cat([obs,picked])
                target=torch.cat([target,y])
                mask=dict(zip(ids.tolist(),y.tolist()))
                writers['pool'].writerows([seed,method,wave,j,int(idx),logits[j].item(),mask.get(j,'')]
                                           for j,idx in enumerate(pool[wave]))
        x=episode(train_x,gen)
        d=normalize(torch.randn((16,4),generator=gen))
        opt.zero_grad(set_to_none=True)
        loss,stats=objective(model,x,d,'sadl' if method=='sadl' else 'sig')
        extra=ce=loss.new_zeros(())
        if anchored:
            extra,ce=anchor_loss(head(model.encoder(obs)).flatten(),target,method.startswith('simple'))
            loss=loss+extra
        loss.backward()
        grad=nn.utils.clip_grad_norm_(params,float('inf'),error_if_nonfinite=True)
        opt.step()
        trace.append([seed,method,i+1,len(target),loss.item(),*stats[:3].tolist(),ce.item(),extra.item(),grad.item()])
        if anchored and (i+1)%75==0:
            tick=time.perf_counter()
            writers['trajectory'].writerow([seed,method,i+1,len(target),direct(model,head,train_x),direct(model,head,test_x)])
            eval_time+=time.perf_counter()-tick
    elapsed=time.perf_counter()-start-eval_time
    weights=dict(model.state_dict())
    if anchored:
        weights.update({'head.'+k:v for k,v in head.state_dict().items()})
    np.savez_compressed(ROOT/f'{seed}_{method}.npz',**{k:v.detach().numpy() for k,v in weights.items()})
    writers['steps'].writerows(trace)
    writers['timing'].writerow([seed,method,elapsed])
    print(seed,method,round(elapsed,4),flush=True)


if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    print(torch.__version__,np.__version__,flush=True)
    with ExitStack() as stack:
        writers={}
        for name,cols in [('steps','seed method step labels loss mse sig bridge ce extra grad'),
                          ('pool','seed method wave index state logit label'),
                          ('trajectory','seed method step labels train test'),
                          ('timing','seed method seconds')]:
            writers[name]=csv.writer(stack.enter_context((ROOT/(name+'.csv')).open('w')),lineterminator='\n')
            writers[name].writerow(cols.split())
        for i in range(12):
            for m in range(6):
                train(201000+i,METHODS[(m+i)%6],writers)
