"""Audit label banks, decoded weights, final direct heads and population probes."""
import csv
from pathlib import Path
import numpy as np
from scipy.special import expit,ndtr
from scipy.stats import t
import torch

root=Path(__file__).parent
names=['full64','plain48','separate','shuffled','self','active64']
N=496*16


def read(name):
    return np.genfromtxt(root/(name+'.csv'),names=True,delimiter=',',dtype=None,encoding='utf8')


def save(name,header,rows):
    with (root/(name+'.csv')).open('w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)


def domain(seed):
    ctx=torch.randperm(1024,generator=torch.Generator().manual_seed(seed+300000)).numpy()
    ids=np.repeat(ctx*16,16)+np.tile(np.arange(16),1024)
    assert np.unique(ids).size==16384
    x=np.where((ids[:,None]&(1<<np.arange(14)))!=0,1.,-1.)
    g=torch.Generator().manual_seed(seed+600000)
    order=torch.randperm(N,generator=g).numpy()
    special=np.arange(N,8192,16)+torch.randint(16,(16,),generator=g).numpy()
    perm=torch.randperm(16,generator=g).numpy()
    flips=torch.rand(8192,generator=torch.Generator().manual_seed(seed+700000)).numpy()<.1
    return x,order,special,perm,flips


def evaluate(seed,name,x):
    with np.load(root/f'{seed}_{name}.npz') as w:
        assert all(np.isfinite(w[k]).all() for k in w.files)
        a=x@w['encoder.0.weight'].T+w['encoder.0.bias']
        h=(a*expit(a))@w['encoder.2.weight'].T+w['encoder.2.bias']
        z=(h[8192:]@w['head.weight'].T+w['head.bias']).ravel()
        hits=((z>=0)==(x[8192:,2]>0)).sum()
        score=(8192+8*hits)/81920
    h-=h[:8192].mean(0)
    train,test=np.split(h,2)
    sigma=.1*max(.001,train.std())
    coef=np.linalg.solve(train.T@train/8192+sigma**2*np.eye(4),train.T@x[:8192,:4]/8192)
    m=x[8192:,:4]*(test@coef)
    sd=sigma*np.linalg.norm(coef,axis=0)
    bits=ndtr(np.divide(m,sd,out=np.zeros_like(m),where=sd>0)).mean(0)
    return score,bits


runs,banks,steps=map(read,['runs','banks','steps'])
assert len(runs)==72 and len(steps)==21600 and len(banks)==12*(4*64+2*48)
np.testing.assert_allclose(steps['loss'],steps['mse']+steps['sig']+steps['aux'],atol=2e-6)
assert np.isfinite(steps['grad']).all()
rows=[]
for seed in range(211000,211012):
    x,order,special,perm,flips=domain(seed)
    y=(x[:8192,2]>0)^flips
    for name in names:
        def take(data):
            return data[(data['seed']==seed)&(data['method']==name)]
        r,b,s=map(take,[runs,banks,steps])
        assert len(r)==1 and np.array_equal(s['step'],np.arange(1,301))
        train=b[b['role']=='train']
        diag=b[b['role']=='diagnostic']
        idx=train['state']
        if name=='active64':
            assert np.array_equal(s['n'],np.repeat([16,32,48,64],75))
            assert np.array_equal(idx[:16],order[:16]) and len(set(idx))==64
            for i in range(4):
                assert set(idx[16*i:16*i+16])<=set(order[256*i:256*i+256])
        else:
            assert np.array_equal(idx,np.r_[order[:48],special] if name=='full64' else order[:48])
            assert (s['n']==len(idx)).all()
        assert np.array_equal(train['label'],y[idx])
        if name in ('separate','shuffled'):
            assert np.array_equal(diag['state'],special)
            assert np.array_equal(diag['label'],y[special] if name=='separate' else y[special][perm])
        else:
            assert len(diag)==0
        if name in ('separate','shuffled','self'):
            w=np.where((s['mask'][:,None]>>np.arange(48))&1,7.,1.)
            w/=w.mean(1,keepdims=True)
            np.testing.assert_allclose(s['kish'],48**2/(w*w).sum(1),rtol=2e-6)
            f=flips[idx]
            wrong=w[:,f].mean() if f.any() else ''
            clean=w[:,~f].mean()
        else:
            assert np.array_equal(s['kish'],s['n'])
            wrong=clean=''
        acc,bits=evaluate(seed,name,x)
        assert abs(r['test'][0]-acc)<=.8/8192+1e-12
        rows.append([seed,name,r['test'][0],*bits,min(bits),s['mse'][-25:].mean(),
                     s['grad'].max(),r['seconds'][0],s['kish'].mean(),wrong,clean])
header='seed method test A1 A2 B1 B2 minimum last25_mse max_grad seconds kish flipped_weight clean_weight'
save('audit',header,rows)
a=read('audit')
summary=[]
group={}
for name in names:
    z=a[a['method']==name]
    group[name]=z['test']
    summary.append([name,*[np.nanmean(z[k]) if np.isfinite(z[k]).any() else '' for k in a.dtype.names[2:]]])
save('summary',header[5:],summary)
pairs=[]
for name in ['full64','plain48','shuffled','self']:
    diff=group['separate']-group[name]
    half=t.ppf(1-.025/4,11)*diff.std(ddof=1)/np.sqrt(12)
    m=diff.mean()
    pairs.append([name,m,m-half,m+half,int(sum(diff>0))])
save('paired','reference difference lower upper wins',pairs)
print('Verified 72 runs, 21600 losses, label banks, Kish sizes and independent direct readouts.')

# Post-protocol files may be absent on a fresh reproduction.
if (root/'schedule.csv').exists():
    sch=read('schedule')
    sb=read('schedule_banks')
    ss=read('schedule_steps')
    assert len(sch)==12 and len(sb)==768 and len(ss)==3600
    np.testing.assert_allclose(ss['loss'],ss['mse']+ss['sig']+ss['aux'],atol=2e-6)
    for row in sch:
        seed=int(row['seed'])
        x,order,_,_,flips=domain(seed)
        idx=order[:1024].reshape(4,256)[:,:16].flatten()
        b=sb[sb['seed']==seed]
        assert np.array_equal(b['state'],idx)
        assert np.array_equal(b['label'],(x[idx,2]>0)^flips[idx])
        assert abs(evaluate(seed,'uniform64',x)[0]-row['uniform'])<=.8/8192+1e-12
        assert row['active']==group['active64'][seed-211000]
    print('Scheduled comparison verified.')
