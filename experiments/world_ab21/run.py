"""AB-21. Run from the repository root with PYTHONPATH=."""
from contextlib import ExitStack
from pathlib import Path
import csv
import time
import numpy as np
import torch
from torch import nn
from torch.nn.functional import normalize, binary_cross_entropy_with_logits
from experiments.world_ab20.run import MiniJEPA, objective, split, episode, direct, choose

ROOT=Path(__file__).parent
METHODS=['full64','plain48','separate','shuffled','self','active64']
GUIDED=('separate','shuffled','self')
N=496*16


def banks(seed):
    x,test,_=split(seed)
    gen=torch.Generator().manual_seed(seed+600000)
    ordinary=torch.randperm(N,generator=gen)
    special=N+16*torch.arange(16)+torch.randint(16,(16,),generator=gen)
    ids=torch.cat((ordinary[:48],special))
    pool=ordinary[:1024].reshape(4,256)
    perm=torch.randperm(16,generator=gen)
    return x,test,ids,pool,perm


def query(seed,ids,features):
    # Shared random tape indexed by state, only queried labels are returned.
    flip=torch.rand(8192,generator=torch.Generator().manual_seed(seed+700000))[ids]<.1
    return ((features[:,2]>0)^flip).float()


def head_gradient(h,logits,y):
    return (logits.sigmoid()-y)[:,None]*torch.cat([h,torch.ones_like(h[:,:1])],1)


@torch.no_grad()
def weights(h,logits,y,dh,dlogits,dy):
    g=head_gradient(h,logits,y)
    d=head_gradient(dh,dlogits,dy).mean(0)
    hits=(g@d)>0
    raw=.25+1.5*hits.float()
    return raw/raw.mean(),hits


def train(seed,method,w,*,uniform=False,destination=ROOT):
    torch.manual_seed(seed)
    model=MiniJEPA()
    model.encoder[0]=nn.Linear(14,32)
    head=nn.Linear(4,1)
    params=list(model.parameters())+list(head.parameters())
    opt=torch.optim.Adam(params,lr=.003)
    x,test,ids,pool,perm=banks(seed)
    gen=torch.Generator().manual_seed(seed+50000)
    count={'full64':64,'active64':0}.get(method,48)
    chosen=ids[:count]
    target=query(seed,chosen,x[chosen])
    if method in ('separate','shuffled'):
        dx=x[ids[48:]]
        dy=query(seed,ids[48:],dx)
        if method=='shuffled':
            dy=dy[perm]
        w['banks'].writerows([seed,method,'diagnostic',int(idx),int(y)] for idx,y in zip(ids[48:],dy))
    start=time.perf_counter()
    trace=[]
    for i in range(300):
        if method=='active64' and i%75==0:
            with torch.no_grad():
                wave=i//75
                batch=pool[wave]
                logits=head(model.encoder(x[batch])).flatten()
                picked=batch[choose(logits,not uniform,wave)]
                chosen=torch.cat([chosen,picked])
                target=torch.cat([target,query(seed,picked,x[picked])])
        inputs=episode(x[:N],gen)
        directions=normalize(torch.randn((16,4),generator=gen))
        opt.zero_grad(set_to_none=True)
        loss,stats=objective(model,inputs,directions,'sig')
        h=model.encoder(x[chosen])
        logits=head(h).flatten()
        ce=binary_cross_entropy_with_logits(logits,target,reduction='none')
        mask=0
        if method in GUIDED:
            with torch.no_grad():
                if method=='self':
                    dh,dl,dy=h,logits,target
                else:
                    dh=model.encoder(dx)
                    dl=head(dh).flatten()
                weight,hits=weights(h,logits,target,dh,dl,dy)
                mask=sum(1<<j for j,hit in enumerate(hits.tolist()) if hit)
        else:
            weight=torch.ones_like(ce)
        aux=.25*(ce*weight).mean()
        loss=loss+aux
        loss.backward()
        grad=nn.utils.clip_grad_norm_(params,float('inf'),error_if_nonfinite=True)
        opt.step()
        trace.append([seed,method,i+1,len(target),loss.item(),stats[0].item(),stats[1].item(),
                      aux.item(),grad.item(),mask,(weight.sum()**2/weight.square().sum()).item()])
    elapsed=time.perf_counter()-start
    w['steps'].writerows(trace)
    w['banks'].writerows([seed,method,'train',int(idx),int(y)] for idx,y in zip(chosen,target))
    score=direct(model,head,test)
    w['runs'].writerow([seed,method,score,elapsed])
    values=dict(model.state_dict())
    values.update({'head.'+k:v for k,v in head.state_dict().items()})
    np.savez_compressed(destination/f'{seed}_{method}.npz',**{k:v.numpy() for k,v in values.items()})
    print(seed,method,score,flush=True)


if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    print(torch.__version__,np.__version__,flush=True)
    with ExitStack() as stack:
        writers={}
        for name,cols in [('steps','seed method step n loss mse sig aux grad mask kish'),
                          ('banks','seed method role state label'),('runs','seed method test seconds')]:
            writers[name]=csv.writer(stack.enter_context((ROOT/(name+'.csv')).open('w')),lineterminator='\n')
            writers[name].writerow(cols.split())
        for i in range(12):
            for m in range(6):
                train(211000+i,METHODS[(i+m)%6],writers)
