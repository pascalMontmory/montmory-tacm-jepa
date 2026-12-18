"""Audit the acquisition log, independently score final weights and compare policies."""
from pathlib import Path
import csv
import numpy as np
from scipy.special import expit,ndtr
from scipy.stats import t
import torch

root=Path(__file__).parent
methods=['sig','sadl','simple_random','anchor_random','simple_active','anchor_active']


def read(file):
    return np.genfromtxt(root/(file+'.csv'),names=True,delimiter=',',dtype=None,encoding='utf8')


def save(file,cols,rows):
    with (root/(file+'.csv')).open('w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(cols.split())
        out.writerows(rows)


def domain(seed):
    gen=torch.Generator().manual_seed(seed+300000)
    ctx=torch.randperm(1024,generator=gen).numpy()
    order=torch.randperm(8192,generator=gen)[:1024].numpy().reshape(4,256)
    ids=np.repeat(ctx*16,16)+np.tile(np.arange(16),1024)
    assert np.array_equal(np.sort(ids),np.arange(16384))
    assert not set(ctx[:512])&set(ctx[512:])
    states=np.where((ids[:,None]&(1<<np.arange(14)))!=0,1.,-1.)
    return states,order


def verify_pool(seed,name,states,order,rows):
    assert len(rows)==1024 and len(set(rows['state']))==1024
    stats=[]
    for i,ids in enumerate(order):
        p=rows[rows['wave']==i]
        assert np.array_equal(p['index'],np.arange(256))
        assert np.array_equal(p['state'],ids)
        picked=np.flatnonzero(~np.isnan(p['label']))
        expected=sorted(range(256),key=lambda j:abs(p['logit'][j]))[:16] if i and name.endswith('active') else range(16)
        assert np.array_equal(picked,sorted(expected))
        gen=torch.Generator().manual_seed(seed+400000+20000*i)
        flip=torch.rand(256,generator=gen).numpy()[picked]<.1
        assert np.array_equal(p['label'][picked],(states[ids[picked],2]>0)^flip)
        stats.append([seed,name,i,abs(p['logit'][picked]).mean(),flip.sum(),p['label'][picked].sum()])
    return stats


def evaluate(seed,name,x):
    with np.load(root/f'{seed}_{name}.npz',allow_pickle=False) as w:
        assert all(np.isfinite(w[k]).all() for k in w.files)
        a=x@w['encoder.0.weight'].T+w['encoder.0.bias']
        h=(a*expit(a))@w['encoder.2.weight'].T+w['encoder.2.bias']
        if name in methods[2:]:
            margin=(h@w['head.weight'].T+w['head.bias']).ravel()
            correct=(margin>=0)==(x[:,2]>0)
            direct=[(.9*u.sum()+.1*(len(u)-u.sum()))/len(u) for u in np.split(correct,2)]
        else:
            direct=['','']
    h-=h[:8192].mean(0)
    train,test=np.split(h,2)
    sigma=.1*max(.001,train.std())
    coef=np.linalg.solve(train.T@train/8192+sigma**2*np.eye(4),train.T@x[:8192,:4]/8192)
    m=x[8192:,:4]*(test@coef)
    sd=sigma*np.linalg.norm(coef,axis=0)
    scores=ndtr(np.divide(m,sd,out=np.zeros_like(m),where=sd>0)).mean(0)
    return direct,scores


steps,pool,curve,timing=map(read,['steps','pool','trajectory','timing'])
assert (len(steps),len(pool),len(curve),len(timing))==(21600,49152,192,72)
for col in steps.dtype.names:
    if col!='method':
        assert np.isfinite(steps[col]).all()
np.testing.assert_allclose(steps['loss'],sum(steps[x] for x in ('mse','sig','bridge','extra')),atol=2e-6)
runs=[]
acquisition=[]
for seed in range(201000,201012):
    x,order=domain(seed)
    bank=pool[pool['seed']==seed]
    for name in methods:
        def select(a):
            return a[(a['seed']==seed)&(a['method']==name)]
        s=select(steps)
        assert np.array_equal(s['step'],np.arange(1,301))
        direct,bits=evaluate(seed,name,x)
        if name in methods[2:]:
            acquisition+=verify_pool(seed,name,x,order,bank[bank['method']==name])
            r=select(curve)
            assert np.array_equal(r['labels'],[16,32,48,64])
            assert np.array_equal(r['step'],[75,150,225,300])
            assert np.array_equal(s['labels'],np.repeat([16,32,48,64],75))
            np.testing.assert_allclose(direct,[r['train'][-1],r['test'][-1]],atol=.8/8192+1e-12,rtol=0)
            threshold=0 if name.startswith('simple') else -.9*np.log(.9)-.1*np.log(.1)
            np.testing.assert_allclose(s['extra'],.25*np.maximum(0,s['ce']-threshold),atol=2e-7)
        else:
            assert not s['labels'].any() and not s['extra'].any()
        runs.append([seed,name,*direct,*bits,min(bits),s['mse'][-25:].mean(),s['grad'].max(),
                     (s['extra']>0).mean(),select(timing)['seconds'].item()])
    for prefix in ['simple','anchor']:
        a,b=[select_name for select_name in (bank[bank['method']==prefix+'_'+p] for p in ['active','random'])]
        assert np.array_equal(a['logit'][:512],b['logit'][:512])
save('runs','seed method train test A1 A2 B1 B2 minimum last25_mse max_grad active seconds',runs)
save('selection','seed method wave mean_abs_logit flipped positives',acquisition)
r=read('runs')
summary=[]
for name in methods:
    z=r[r['method']==name]
    summary.append([name,*[z[k].mean() if not np.isnan(z[k]).all() else '' for k in r.dtype.names[2:]]])
save('summary',' '.join(r.dtype.names[1:]),summary)
pairs=[]
for i,j in [(4,2),(5,3),(3,2),(5,4)]:
    left,right=methods[i],methods[j]
    d=r['test'][r['method']==left]-r['test'][r['method']==right]
    w=t.ppf(1-.025/4,11)*d.std(ddof=1)/np.sqrt(12)
    pairs.append([left,right,d.mean(),d.mean()-w,d.mean()+w,int(sum(d>0))])
save('paired','left right difference lower upper wins',pairs)
print('Verified 72 runs, 21600 steps, 49152 candidates, 3072 training labels.')
