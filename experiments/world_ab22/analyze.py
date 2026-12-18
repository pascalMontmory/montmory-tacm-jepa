"""Audit all schedules, common labels, direct heads and paired contrasts."""
from pathlib import Path
import csv
import numpy as np
from scipy.special import expit
from scipy.stats import t
import torch

root=Path(__file__).parent
seeds=list(range(221000,221012))
policies=['bulk','even','instant','memory','replay']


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
    order=torch.randperm(496*16,generator=torch.Generator().manual_seed(seed+600000)).numpy()
    flips=torch.rand(8192,generator=torch.Generator().manual_seed(seed+700000)).numpy()<.1
    return x,order[:1024].reshape(4,256),(x[:8192,2]>0)^flips


def verify_head(key,x):
    with np.load(root/('_'.join(map(str,key))+'.npz')) as w:
        assert all(np.isfinite(w[k]).all() for k in w.files)
        a=x@w['encoder.0.weight'].T+w['encoder.0.bias']
        h=(a*expit(a))@w['encoder.2.weight'].T+w['encoder.2.bias']
        z=(h@w['head.weight'].T+w['head.bias']).ravel()
    hits=((z>=0)==(x[:,2]>0)).sum()
    return (8192+8*hits)/81920


def dates(row):
    return [int(row[k]) for k in ('t0','t1','t2','t3')]


def check_decisions(policy,d,when):
    if policy in ('bulk','even','replay'):
        assert len(d)==0
        return
    times=[0]
    streak=0
    for i,r in enumerate(d,1):
        assert r['time']==30*i and len(times)==r['k']<4
        assert r['prior']==(streak>0)
        streak=streak+1 if r['ce']<=.5 else 0
        ready=streak>=(2 if policy=='memory' else 1)
        force=(9-i)==4-len(times) and not ready
        if ready or force:
            times.append(30*i)
            streak=0
        assert (r['forced'],r['ask'],r['state'])==(force,force or ready,streak>0)
    assert times==when


runs,banks,steps,dec=map(read,['runs','banks','steps','decisions'])
assert (len(runs),len(banks),len(steps))==(120,7680,36000)
assert np.isfinite(steps['grad']).all()
np.testing.assert_allclose(steps['loss'],steps['mse']+steps['sig']+steps['aux'],atol=2e-6)
lookup={(r['seed'],r['selection'],r['policy']):r for r in runs}
assert len(lookup)==120
summary=[]
results={}
audit=[]
for seed in seeds:
    x,pool,y=domain(seed)
    arrays=[data[data['seed']==seed] for data in (banks,steps,dec)]
    for sel in ('uniform','active'):
        for policy in policies:
            key=seed,sel,policy
            r=lookup[key]
            b,s,d=[a[(a['selection']==sel)&(a['policy']==policy)] for a in arrays]
            when=dates(r)
            if policy=='bulk':
                assert when==[0]*4
            if policy=='even':
                assert when==[0,75,150,225]
            if policy=='replay':
                assert when==dates(lookup[seeds[(seeds.index(seed)+1)%12],sel,'memory'])
            check_decisions(policy,d,when)
            assert np.array_equal(s['step'],np.arange(1,301))
            assert np.array_equal(s['n'],16*np.searchsorted(when,np.arange(300),side='right'))
            assert s['n'].sum()==19200-16*sum(when)
            assert len(np.unique(b['state']))==len(b)==64
            assert np.array_equal(b['label'],y[b['state']])
            for i,c in enumerate(pool):
                z=b[b['wave']==i]
                assert len(z)==16 and (z['time']==when[i]).all()
                assert set(z['state'])<=set(c)
                if i==0 or sel=='uniform':
                    assert np.array_equal(z['state'],c[:16])
            assert abs(verify_head(key,x[8192:])-r['test'])<=.8/8192+1e-12
            audit.append([*key,r['test'],*when[1:],s['n'].sum(),len(d),d['forced'].sum(),
                          s['mse'][-25:].mean(),r['seconds'],s['grad'].max()])
            results.setdefault((sel,policy),[]).append(r['test'])
save('audit','seed selection policy test t1 t2 t3 exposures checks forced last25_mse seconds max_grad',audit)
for key in results:
    results[key]=np.asarray(results[key])
    vals=np.array([row[3:] for row in audit if tuple(row[1:3])==key])
    summary.append([*key,*vals.mean(0)])
save('summary','selection policy test t1 t2 t3 exposures checks forced last25_mse seconds max_grad',summary)
u=lambda k: results['uniform',k]
a=lambda k: results['active',k]
diffs={'timing':u('even')-u('bulk'),'selection':a('even')-u('even'),
       'memory':u('memory')-u('instant'),'interaction':a('even')-u('even')-a('bulk')+u('bulk')}
pairs=[]
for name,diff in diffs.items():
    half=t.ppf(1-.025/4,11)*diff.std(ddof=1)/np.sqrt(12)
    m=diff.mean()
    pairs.append([name,m,m-half,m+half,int(sum(diff>0))])
save('paired','contrast difference lower upper wins',pairs)
save('differences','seed timing selection memory interaction',zip(seeds,*diffs.values()))
print('Verified 120 runs, 7680 label assignments, 36000 losses and',len(dec),'decisions.')

if (root/'extra_runs.csv').exists():
    import collections
    margins=collections.defaultdict(list)
    with (root/'extra_margins.csv').open() as f:
        reader=csv.reader(f)
        next(reader)
        for seed,policy,wave,step,*scores in reader:
            margins[int(seed),policy,int(wave)].append((int(step),np.array(scores,dtype=np.float32)))
    er,eb,es,ed=map(read,['extra_runs','extra_banks','extra_steps','extra_decisions'])
    assert (len(er),len(eb),len(es))==(24,1536,7200)
    np.testing.assert_allclose(es['loss'],es['mse']+es['sig']+es['aux'],atol=2e-6)
    dif=[]
    for policy in ('even','memory'):
        for seed in seeds:
            x,pool,y=domain(seed)
            r,b,s,d=[z[(z['seed']==seed)&(z['policy']==policy)] for z in (er,eb,es,ed)]
            assert len(r)==1 and len(b)==64 and len(s)==300
            when=dates(r[0])
            check_decisions(policy,d,when)
            if policy=='even':
                assert when==[0,75,150,225]
            assert np.array_equal(s['n'],16*np.searchsorted(when,np.arange(300),side='right'))
            assert np.array_equal(b['label'],y[b['state']])
            assert np.array_equal(b['state'][:16],pool[0,:16])
            for i in range(1,4):
                z=margins[seed,policy,i]
                assert [v[0] for v in z]==list(range(when[i-1]+15,when[i]+1,15))
                avg=z[0][1]
                for _,v in z[1:]:
                    avg=(avg+v)/2
                idx=avg.argsort(kind='stable')[:16]
                assert np.array_equal(b['state'][16*i:16*i+16],pool[i,idx])
            assert abs(verify_head((seed,'persistent',policy),x[8192:])-r['test'][0])<=.8/8192+1e-12
            base=lookup[seed,'active',policy]['test']
            dif.append([seed,policy,r['test'][0],base,r['test'][0]-base])
        print(policy,'persistent, instant, difference',np.mean([v[2:] for v in dif[-12:]],axis=0))
    save('extra_comparison','seed policy persistent instantaneous difference',dif)
