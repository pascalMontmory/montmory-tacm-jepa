"""AB-16. Run from repo root after fetch.sh, with PYTHONPATH=."""
import csv
import time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn.functional import normalize
from baselines.core import sig, sadl

HERE = Path(__file__).parent
METHODS = ('bare','sig','sadl','lag1','contrast')
STEPS = 300


def episodes(g,n):
    def signs(p=.5):
        return (torch.rand((n,2),generator=g)<p).float()*2-1
    a,b=signs(),signs()
    a1=a*signs(.99)
    return torch.stack([torch.cat(pair,1) for pair in (
        (a,b),(a1,signs()),(a1*signs(.99),b*signs(.9)))])


def mlp():
    return nn.Sequential(nn.Linear(4,32),nn.SiLU(),nn.Linear(32,4))


class MiniJEPA(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder=mlp()
        self.project=nn.Linear(4,4)
        self.predict=mlp()

    def forward(self,x):
        h=self.encoder(x)
        z=self.project(h)
        return h,z,self.predict(z[0])


def corr(x,y):
    def centered(v):
        return normalize((v-v.mean(0)).flatten(),dim=0,eps=1e-8)
    return centered(x)@centered(y)


def objective(model,x,directions,method):
    h,z,pred=model(x[:3 if method=='contrast' else 2])
    mse=(pred-z[1]).square().mean()
    reg=bridge=active=lag=mse.new_zeros(())
    if method=='sadl':
        out=sadl(directions)(h[0][:,None],z[0][None])
        reg,bridge,active=out['sigreg_potential'],out['rvp_loss'],out['bridge_active']
    elif method!='bare':
        reg=.03*sig(z[0],directions)
    if method in ('lag1','contrast'):
        lag=.5*corr(z[0],z[1])
        if method=='contrast':
            lag=lag-.5*corr(z[0],z[2])
    return mse+reg+bridge+lag,torch.stack([mse,reg,bridge,active,lag]).detach()


def probe(v,noise,labels):
    centered=v[:2048]-v[:2048].mean(0)
    scale=max(.001,centered.std())
    design=np.column_stack([v+noise*scale,np.ones(len(v))])
    coef=np.linalg.lstsq(design[:2048],labels[:2048],rcond=None)[0]
    return np.mean((design[2048:]@coef>=0)==(labels[2048:]>0),axis=0)


@torch.no_grad()
def evaluate(model,seed):
    g=torch.Generator().manual_seed(seed+100000)
    x=episodes(g,6144)
    h,z,pred=model(x)
    labels=torch.stack([x[2,:,2],x[1,:,2],x[0,:,0]],1).numpy()
    noise=.1*torch.randn((6144,4),generator=g).numpy()
    out={'mse':float((pred[2048:]-z[1,2048:]).square().mean()),
         'c1':float(corr(z[0],z[1])),'c2':float(corr(z[0],z[2]))}
    for name,v in [('h',h[0]),('z',z[0])]:
        v=v.numpy().astype(float)
        clean=probe(v,0,labels)
        acc,negative,a=probe(v,noise,labels)
        s=np.linalg.svd(v[2048:]-v[2048:].mean(0),compute_uv=False)**2
        p=s[s>0]/s.sum()
        for key,val in zip(('future','clean','negative','a','rank','spread'),
                           (acc,clean[0],negative,a,np.exp(-p@np.log(p)) if len(p) else 0,
                            np.sqrt(s.sum()/(4096*4)))):
            out[name+'_'+key]=float(val)
    return out


def train(seed,method):
    torch.manual_seed(seed)
    model=MiniJEPA()
    opt=torch.optim.Adam(model.parameters(),lr=.003)
    g=torch.Generator().manual_seed(seed+50000)
    start=time.perf_counter()
    rows=[]
    for step in range(1,STEPS+1):
        x=episodes(g,128)
        directions=normalize(torch.randn((16,4),generator=g))
        opt.zero_grad(set_to_none=True)
        loss,stats=objective(model,x,directions,method)
        loss.backward()
        grad=nn.utils.clip_grad_norm_(model.parameters(),float('inf'),error_if_nonfinite=True)
        opt.step()
        rows.append([seed,method,step,loss.item(),*stats.tolist(),grad.item()])
    elapsed=time.perf_counter()-start
    np.savez_compressed(HERE/f"{seed}_{method}.npz",**{k:v.detach().numpy() for k,v in model.state_dict().items()})
    return rows,dict(seed=seed,method=method,seconds=elapsed,**evaluate(model,seed))


if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    print(torch.__version__,np.__version__,flush=True)
    with (HERE/'steps.csv').open('w') as f,(HERE/'runs.csv').open('w') as r:
        trace=csv.writer(f,lineterminator='\n')
        trace.writerow('seed method step loss mse sig bridge active lag grad'.split())
        writer=None
        for i in range(10):
            for m in range(5):
                rows,result=train(161000+i,METHODS[(m+i)%5])
                trace.writerows(rows)
                if writer is None:
                    writer=csv.DictWriter(r,fieldnames=result,lineterminator='\n')
                    writer.writeheader()
                writer.writerow(result)
                f.flush()
                r.flush()
                print(result['seed'],result['method'],result['h_future'],result['seconds'],flush=True)
