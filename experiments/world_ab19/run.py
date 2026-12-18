"""AB-19. Matched anchor banks, independent of probe and online batches."""
import time
import csv
import math
from pathlib import Path
import numpy as np
import torch
from torch.nn.functional import normalize, binary_cross_entropy_with_logits
from experiments.world_ab16.run import MiniJEPA, episodes, objective, evaluate, STEPS

ROOT=Path(__file__).parent
METHODS=['sig','sadl','simple16','anchor16','simple64','anchor64','shuffle64']
ENTROPY=-.9*math.log(.9)-.1*math.log(.1)


def bank(seed,method):
    gen=torch.Generator().manual_seed(seed+200000)
    x=episodes(gen,64)
    y=(x[2,:,2]+1)/2
    if method=='shuffle64':
        y=y[torch.randperm(64,generator=gen)]
    n=16 if method.endswith('16') else 64
    return x[0,:n],y[:n]


def anchor_loss(logits,y,simple):
    ce=binary_cross_entropy_with_logits(logits,y)
    return .25*(ce if simple else (ce-ENTROPY).relu()),ce


def train(seed,method):
    torch.manual_seed(seed)
    model=MiniJEPA()
    anchored=method not in ('sig','sadl')
    params=list(model.parameters())
    if anchored:
        head=torch.nn.Linear(4,1)
        params+=list(head.parameters())
        obs,target=bank(seed,method)
    opt=torch.optim.Adam(params,lr=.003)
    g=torch.Generator().manual_seed(seed+50000)
    start=time.perf_counter()
    rows=[]
    for step in range(1,STEPS+1):
        x=episodes(g,128)
        d=normalize(torch.randn((16,4),generator=g))
        opt.zero_grad(set_to_none=True)
        loss,stats=objective(model,x,d,'sadl' if method=='sadl' else 'sig')
        ce=extra=loss.new_zeros(())
        if anchored:
            extra,ce=anchor_loss(head(model.encoder(obs)).flatten(),target,method.startswith('simple'))
            loss=loss+extra
        loss.backward()
        grad=torch.nn.utils.clip_grad_norm_(params,float('inf'),error_if_nonfinite=True)
        opt.step()
        rows.append([seed,method,step,loss.item(),*stats[:3].tolist(),ce.item(),extra.item(),grad.item()])
    elapsed=time.perf_counter()-start
    weights=dict(model.state_dict())
    direct=''
    if anchored:
        weights.update({'head.'+k:v for k,v in head.state_dict().items()})
        with torch.no_grad():
            test=episodes(torch.Generator().manual_seed(seed+100000),6144)[:,2048:]
            yhat=head(model.encoder(test[0])).flatten()>=0
            direct=(yhat==(test[2,:,2]>0)).float().mean().item()
    np.savez_compressed(ROOT/f'{seed}_{method}.npz',**{k:v.detach().numpy() for k,v in weights.items()})
    return rows,dict(seed=seed,method=method,seconds=elapsed,**evaluate(model,seed),direct=direct)


if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    print(torch.__version__,np.__version__,flush=True)
    with (ROOT/'steps.csv').open('w') as f,(ROOT/'runs.csv').open('w') as r:
        trace=csv.writer(f,lineterminator='\n')
        trace.writerow('seed method step loss mse sig bridge ce extra grad'.split())
        writer=None
        for i in range(12):
            for m in range(7):
                rows,result=train(191000+i,METHODS[(m+i)%7])
                trace.writerows(rows)
                if writer is None:
                    writer=csv.DictWriter(r,fieldnames=result,lineterminator='\n')
                    writer.writeheader()
                writer.writerow(result)
                f.flush()
                r.flush()
                print(result['seed'],result['method'],result['h_future'],result['h_a'],flush=True)
