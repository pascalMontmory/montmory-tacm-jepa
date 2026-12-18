"""Recompute the two noisy probes via NumPy/QR and audit every control step."""
import csv
from pathlib import Path
import numpy as np
from scipy.special import expit
from scipy.stats import t
import torch

root=Path(__file__).parent


def validate(seed,method):
    gen=torch.Generator().manual_seed(seed+100000)
    x=torch.rand((6,6144,2),generator=gen).numpy()
    state=np.hstack([x[0],x[1]])<.5
    future=np.where(x[5,:,0]<.9,1,-1)*np.where(state[:,2],1,-1)
    target=np.column_stack([future,np.where(state[:,0],1,-1)])
    with np.load(root/f'{seed}_{method}.npz') as w:
        a=(state*2.-1)@w['encoder.0.weight'].T+w['encoder.0.bias']
        h=(a*expit(a))@w['encoder.2.weight'].T+w['encoder.2.bias']
    scale=max(.001,np.sqrt(h[:2048].var(0).mean()))
    design=np.column_stack([h+.1*scale*torch.randn((6144,4),generator=gen).numpy(),np.ones(len(h))])
    q,u=np.linalg.qr(design[:2048])
    beta=np.linalg.solve(u,q.T@target[:2048])
    pred=design[2048:]@beta>=0
    return (*np.mean(pred==(target[2048:]>0),axis=0),
            np.mean(pred[:,0]==state[2048:,2]),np.mean(future[2048:]==np.where(state[2048:,2],1,-1)))


def read(name):
    data=np.genfromtxt(root/name,delimiter=',',names=True,dtype=None,encoding='utf8')
    assert all(np.isfinite(data[key]).all() for key in data.dtype.names if key!='method')
    return data


def write(name,header,rows):
    with (root/name).open('w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header)
        out.writerows(rows)


names=['sig','sadl','memory','iso','mean1','spec1','mean12','spec12']
runs=read('runs.csv')
steps=read('steps.csv')
bits=read('bits.csv')
assert len(runs)==len(bits)==96 and len(steps)==28800
assert np.allclose(steps['loss'],sum(steps[x] for x in ('mse','sig','bridge','feedback','iso','lag1','lag2')),atol=2e-6)
scores={}
checks=[]
summary=[]
metrics=list(runs.dtype.names[2:])
for name in names:
    g=np.sort(runs[runs['method']==name],order='seed')
    b=np.sort(bits[bits['method']==name],order='seed')
    assert list(g['seed'])==list(b['seed'])==list(range(181000,181012))
    s=steps[steps['method']==name]
    for r in g:
        seed=int(r['seed'])
        z=s[s['seed']==seed]
        assert np.array_equal(z['step'],np.arange(1,301))
        acc,a,fidelity,oracle=validate(seed,name)
        assert abs(acc-r['h_future'])<=1/4096 and abs(a-r['h_a'])<=1/4096
        checks.append([name,seed,acc,a,fidelity,oracle])
    allbits=np.array([b[k] for k in ('A1','A2','B1','B2')])
    scores[name]=allbits.min(0)
    summary.append([name,*[g[k].mean() for k in metrics],s['grad'].max(),
                    *allbits.mean(1),scores[name].mean(),scores[name].min(),
                    bool(g['h_a'].mean()>=.98 and g['h_future'].mean()>=.9)])
write('validation.csv','method seed future_qr a_qr fidelity oracle'.split(),checks)
write('summary.csv',['method',*metrics,'max_grad','A1','A2','B1','B2','primary','worst_seed','joint'],summary)
pairs=[]
diffs=[]
for j in ('1','12'):
    diff=scores['spec'+j]-scores['mean'+j]
    w=t.ppf(1-.025/2,11)*diff.std(ddof=1)/np.sqrt(12)
    m=diff.mean()
    pairs.append([j,m,m-w,m+w])
    diffs.extend([[j,181000+i,v] for i,v in enumerate(diff)])
write('paired.csv','lags difference lower upper'.split(),pairs)
write('differences.csv','lags seed difference'.split(),diffs)
print('Verified 96 paired runs and 28800 losses.')
