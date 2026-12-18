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
    direct=None
    if method not in ('sig','sadl'):
        with np.load(root/f'{seed}_{method}.npz') as w:
            direct=np.mean(((h[2048:]@w['head.weight'].T+w['head.bias']).ravel()>=0)==(future[2048:]>0))
    return (direct,*np.mean(pred==(target[2048:]>0),axis=0),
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


names=['sig','sadl','simple16','anchor16','simple64','anchor64','shuffle64']
runs=np.genfromtxt(root/'runs.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
steps=read('steps.csv')
bits=read('bits.csv')
assert len(runs)==len(bits)==84 and len(steps)==25200
assert np.allclose(steps['loss'],sum(steps[x] for x in ('mse','sig','bridge','extra')),atol=2e-6)
groups={}
checks=[]
summary=[]
metrics=list(runs.dtype.names[2:-1])
for name in names:
    g=np.sort(runs[runs['method']==name],order='seed')
    b=np.sort(bits[bits['method']==name],order='seed')
    assert list(g['seed'])==list(b['seed'])==list(range(191000,191012))
    groups[name]=g
    s=steps[steps['method']==name]
    threshold=0 if name.startswith('simple') else -.9*np.log(.9)-.1*np.log(.1)
    np.testing.assert_allclose(s['extra'],.25*np.maximum(0,s['ce']-threshold),atol=1e-7)
    for r in g:
        seed=int(r['seed'])
        z=s[s['seed']==seed]
        assert np.array_equal(z['step'],np.arange(1,301))
        direct,acc,a,fidelity,oracle=validate(seed,name)
        assert abs(acc-r['h_future'])<=1/4096 and abs(a-r['h_a'])<=1/4096
        if direct is not None:
            assert abs(direct-r['direct'])<=1/4096
        checks.append([name,seed,acc,a,fidelity,oracle,direct])
    allbits=np.array([b[k] for k in ('A1','A2','B1','B2')])
    summary.append([name,*[g[k].mean() for k in metrics],s['grad'].max(),
                    allbits.min(0).mean(),(s['extra']>0).mean(),
                    g['direct'].mean() if name not in ('sig','sadl') else '',
                    bool(g['h_a'].mean()>=.98 and g['h_future'].mean()>=.9)])
write('validation.csv','method seed future_qr a_qr fidelity oracle direct'.split(),checks)
write('summary.csv',['method',*metrics,'max_grad','min_bits','active','direct','joint'],summary)
pairs=[]
for budget in ('16','64'):
    for ref in ('simple'+budget,'sig'):
        for metric in ('h_future','h_a'):
            diff=groups['anchor'+budget][metric]-groups[ref][metric]
            w=t.ppf(1-.025/8,11)*diff.std(ddof=1)/np.sqrt(12)
            m=diff.mean()
            pairs.append([budget,ref,metric,m,m-w,m+w])
write('paired.csv','budget reference metric difference lower upper'.split(),pairs)
print('Verified 84 paired runs and 25200 losses.')
