"""Recompute the two noisy probes via NumPy/QR and audit every control step."""
import csv
from pathlib import Path
import numpy as np
from scipy.special import expit
from scipy.stats import t
import torch

root=Path(__file__).parent
names=['sig','sadl','w15','w25','w35','w50','reactive','memory']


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


runs=read('runs.csv')
steps=read('steps.csv')
assert len(runs)==96 and len(steps)==28800
assert np.allclose(steps['loss'],sum(steps[x] for x in ('mse','sig','bridge','lag')),atol=2e-6)
groups={}
checks=[]
summary=[]
metrics=list(runs.dtype.names[2:])
for name in names:
    g=np.sort(runs[runs['method']==name],order='seed')
    assert list(g['seed'])==list(range(171000,171012))
    groups[name]=g
    s=steps[steps['method']==name]
    for r in g:
        seed=int(r['seed'])
        z=s[s['seed']==seed]
        assert np.array_equal(z['step'],np.arange(1,301))
        if name in ('memory','reactive'):
            obs=z['observed']
            state=obs if name=='reactive' else .9*np.r_[.49,z['state'][:-1]]+.1*obs
            np.testing.assert_allclose(z['state'],state,atol=1e-12)
            np.testing.assert_allclose(z['weight'],np.clip(1.5*state-.485,0,.5),atol=1e-12)
        else:
            assert np.all(z['weight']==(int(name[1:])/100 if name.startswith('w') else 0))
        np.testing.assert_allclose(z['lag'],z['observed']*z['weight'],atol=1e-7)
        b,a,fidelity,oracle=validate(seed,name)
        assert abs(b-r['h_future'])<=1/4096 and abs(a-r['h_a'])<=1/4096
        checks.append([name,seed,b,a,fidelity,oracle])
    f=np.mean([v[4] for v in checks[-12:]])
    summary.append([name,*[g[k].mean() for k in metrics],s['weight'].mean(),s['weight'].std(),
                    s['grad'].max(),f,.1+.8*f,int((g['h_a']>=.98).sum()),
                    bool(g['h_a'].mean()>=.98 and g['h_future'].mean()>=.9)])
write('validation.csv','method seed future_qr a_qr fidelity oracle'.split(),checks)
write('summary.csv',['method',*metrics,'mean_weight','sd_weight','max_grad','fidelity','expected_future','a_pass_seeds','joint'],summary)
pairs=[]
for name in names[:-1]:
    for metric in ('h_future','h_a'):
        diff=groups['memory'][metric]-groups[name][metric]
        se=diff.std(ddof=1)/np.sqrt(12)
        d=t.ppf(.975,11)*se
        e=t.ppf(1-.025/14,11)*se
        m=diff.mean()
        pairs.append([name,metric,m,m-d,m+d,m-e,m+e])
write('paired.csv','reference metric difference lower upper simultaneous_lower simultaneous_upper'.split(),pairs)
print('Verified 96 paired runs and 28800 steps. Empirical oracle:', np.mean([r[-1] for r in checks]))
