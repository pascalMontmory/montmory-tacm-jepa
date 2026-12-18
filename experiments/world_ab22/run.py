"""Crossed temporal and selection pilot. Use PYTHONPATH=. at repository root."""
from contextlib import ExitStack
from pathlib import Path
import csv
import time
import numpy as np
import torch
from torch import nn
from torch.nn.functional import normalize, binary_cross_entropy_with_logits as bce
from experiments.world_ab21.run import MiniJEPA, objective, banks, episode, query, choose, direct, N

ROOT=Path(__file__).parent
SEEDS=list(range(221000,221012))
SELECT=['uniform','active']
POLICIES=['bulk','even','instant','memory','replay']


def transition(policy,i,k,prior,ce):
    assert i in range(30,241,30) and 1<=k<=3
    good=ce<=.5
    ready=good and (policy=='instant' or prior)
    deadline=4-k==(240-i)//30+1
    acquire=ready or deadline
    return bool(acquire),bool(good and not acquire),bool(deadline and not ready)


def train(seed,sel,policy,w,replay=None):
    torch.manual_seed(seed)
    model=MiniJEPA()
    model.encoder[0]=nn.Linear(14,32)
    head=nn.Linear(4,1)
    params=list(model.parameters())+list(head.parameters())
    opt=torch.optim.Adam(params,lr=.003)
    x,test,_,pool,_=banks(seed)
    gen=torch.Generator().manual_seed(seed+50000)
    chosen=torch.empty(0,dtype=torch.long)
    target=torch.empty(0)
    dates=[]
    fixed={'bulk':[0]*4,'even':[0,75,150,225],'replay':replay}.get(policy)
    margins=None
    prior=False
    trace=[]
    decisions=[]
    records=[]
    start=time.perf_counter()
    for i in range(300):
        with torch.no_grad():
            count=fixed.count(i) if fixed is not None else int(i==0)
            if fixed is None and len(dates)<4 and i in range(30,241,30):
                ce=bce(head(model.encoder(x[chosen])).flatten(),target).item()
                ask,state,forced=transition(policy,i,len(dates),prior,ce)
                decisions.append([seed,sel,policy,i,len(dates),int(prior),ce,int(ask),int(state),int(forced)])
                prior=state
                count=int(ask)
            if sel=='persistent' and 0<len(dates)<4 and i%15==0:
                wave=len(dates)
                now=head(model.encoder(x[pool[wave]])).flatten().abs()
                margins=now if margins is None else .5*margins+.5*now
                w['margins'].writerow([seed,policy,wave,i,*now.tolist()])
            for _ in range(count):
                wave=len(dates)
                candidates=pool[wave]
                logits=head(model.encoder(x[candidates])).flatten()
                if sel=='persistent' and wave:
                    assert margins is not None
                    ids=torch.argsort(margins,stable=True)[:16]
                    margins=None
                else:
                    ids=choose(logits,sel=='active',wave)
                picked=candidates[ids]
                y=query(seed,picked,x[picked])
                records.extend([seed,sel,policy,wave,i,j,int(idx),v]
                               for j,(idx,v) in enumerate(zip(picked.tolist(),y.tolist())))
                chosen=torch.cat([chosen,picked])
                target=torch.cat([target,y])
                dates.append(i)
        inputs=episode(x[:N],gen)
        d=normalize(torch.randn((16,4),generator=gen))
        opt.zero_grad(set_to_none=True)
        loss,stats=objective(model,inputs,d,'sig')
        aux=.25*bce(head(model.encoder(x[chosen])).flatten(),target)
        loss=loss+aux
        loss.backward()
        grad=nn.utils.clip_grad_norm_(params,float('inf'),error_if_nonfinite=True)
        opt.step()
        trace.append([seed,sel,policy,i+1,len(target),loss.item(),stats[0].item(),stats[1].item(),aux.item(),grad.item()])
    elapsed=time.perf_counter()-start
    assert len(dates)==4 and len(chosen.unique())==64
    score=direct(model,head,test)
    for name,data in [('steps',trace),('decisions',decisions),('banks',records)]:
        w[name].writerows(data)
    w['runs'].writerow([seed,sel,policy,*dates,score,elapsed])
    values=dict(model.state_dict())
    values.update({'head.'+k:v for k,v in head.state_dict().items()})
    np.savez_compressed(ROOT/f'{seed}_{sel}_{policy}.npz',**{k:v.numpy() for k,v in values.items()})
    print(seed,sel,policy,dates,score,flush=True)
    return dates


if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    print(torch.__version__,np.__version__,flush=True)
    with ExitStack() as stack:
        writers={}
        for name,cols in [('steps','step n loss mse sig aux grad'),('decisions','time k prior ce ask state forced'),
                          ('banks','wave time position state label'),('runs','t0 t1 t2 t3 test seconds')]:
            writers[name]=csv.writer(stack.enter_context((ROOT/(name+'.csv')).open('w')),lineterminator='\n')
            writers[name].writerow(('seed selection policy '+cols).split())
        dates={}
        arms=[(s,p) for s in SELECT for p in POLICIES[:-1]]
        for i,seed in enumerate(SEEDS):
            for m in range(8):
                s,p=arms[(m+i)%8]
                schedule=train(seed,s,p,writers)
                if p=='memory':
                    dates[seed,s]=schedule
        for i,seed in enumerate(SEEDS):
            for s in SELECT:
                train(seed,s,'replay',writers,dates[SEEDS[(i+1)%12],s])
