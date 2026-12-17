import csv,time
import jax
from scipy.linalg import hadamard
from scipy.stats import qmc
from scipy.special import ndtri
from baselines.core import *
from controllers.policy import policy
from experiments.bank import batch,families

methods = 'official pcg montmory threefry philox sobol qr hadamard control axes sticky adaptive memory ipw bandit'.split()
official = EppsPulley()
rng = np.random.default_rng


def unit(a):
    return a/np.linalg.norm(a,axis=1,keepdims=True)


def evaluate(x,k,name,seed):
    n,d=x.shape
    g=rng(seed)
    weights=np.ones(k)
    if name=='official':
        a=torch.nn.functional.normalize(torch.randn(k,d,generator=torch.Generator().manual_seed(seed)))
        v=official(torch.tensor(x,dtype=torch.float32)@a.T).numpy()
        a=a.numpy()
    else:
        if name=='montmory': a=sources.normal(seed,k,d)
        elif name=='threefry':
            key=jax.random.key(seed,impl='threefry2x32')
            a=np.asarray(jax.random.normal(key,(k,d)),float)
        elif name=='philox': a=np.random.Generator(np.random.Philox(seed)).normal(size=(k,d))
        elif name=='sobol':
            u=qmc.Sobol(d,scramble=True,seed=seed).random_base2(k.bit_length()-1)
            a=ndtri(u.clip(1e-12,1-1e-12))
        elif name=='qr': a=np.linalg.qr(g.normal(size=(d,k)))[0].T
        elif name=='hadamard': a=hadamard(d)[g.permutation(d)[:k]]*g.choice([-1,1],d)
        elif name in ('pcg','control'): a=g.normal(size=(k,d))
        else: a,weights=policy(x,np.empty((k,d)),name,g)
        a=unit(a)
        y=x@a.T
        v=score(y)*weights
        if name=='control':
            v-=beta*n*(y.mean(0)**2-np.mean(x.mean(0)**2))
    return v,a,weights


with open('results/raw.csv','w') as file:
    out=csv.writer(file)
    out.writerow('n d k h family seed method score us coverage lag_product ess_weights bytes_av'.split())
    for n,d,k,h in [(32,8,8,.6),(64,16,8,.9),(64,16,16,.9)]:
        for name in methods: evaluate(batch(1,n,d,'null',h),k,name,1)
        for f in ['cal']+families+['fixed']:
            for j in range(199 if f=='cal' else 100):
                seed=(10000 if f=='cal' else 20000)+j
                x=batch(30000 if f=='fixed' else seed,n,d,'offset' if f=='fixed' else f,h)
                if f=='fixed' and j==0:
                    g=rng(33201)
                    target=np.mean([score(x@unit(g.normal(size=(512,d))).T).mean() for _ in range(64)])
                    print(n,d,k,'fixed spherical target',target,flush=True)
                for name in methods:
                    start=time.perf_counter_ns()
                    v,a,wgt=evaluate(x,k,name,seed+40000)
                    elapsed=(time.perf_counter_ns()-start)/1000
                    gram=a@a.T
                    out.writerow([n,d,k,h,f,seed,name,v.mean(),elapsed,k*k/(gram**2).sum(),
                                  np.mean(np.diag(gram,1)**2),wgt.sum()**2/(wgt@wgt),a.nbytes+v.nbytes])
            file.flush()
