import csv
from collections import defaultdict
import numpy as np
from scipy.stats import binomtest


def read(name):
    with open('results/'+name+'.csv') as stream:
        yield from csv.DictReader(stream)


def summarize(writer,key,groups):
    cal=sorted(groups['cal'])
    assert len(cal)==199
    threshold=cal[189]
    for f,values in groups.items():
        if f in ('cal','fixed'): continue
        assert len(values)==100
        k=sum(x>threshold for x in values)
        ci=binomtest(k,100).proportion_ci(method='wilson')
        writer.writerow([*key,f,threshold,k/100,ci.low,ci.high])


groups=defaultdict(lambda:defaultdict(list))
stats=defaultdict(list)
for row in read('raw'):
    key=tuple(row[k] for k in ('n','d','k','method'))
    f=row['family']
    groups[key][f].append(float(row['score']))
    if f=='fixed':
        stats[key].append([float(row[k]) for k in 'us coverage lag_product ess_weights bytes_av'.split()])
with open('results/run.log') as stream:
    targets={tuple(l.split()[:3]):float(l.split()[-1]) for l in stream}
assert len(groups)==45 and len(targets)==3
with open('results/power.csv','w') as stream, open('results/errors.csv','w') as errors:
    out=csv.writer(stream)
    out.writerow('n d k method family threshold rate low high'.split())
    err=csv.writer(errors)
    err.writerow('n d k method bias var rmse rho1 ESS_AR1_proxy us coverage lag_sq weight_ess bytes_av'.split())
    for key,g in groups.items():
        summarize(out,key,g)
        v=np.array(g['fixed'])-targets[key[:3]]
        assert len(v)==100
        rho=np.corrcoef(v[1:],v[:-1])[0,1]
        err.writerow([*key,v.mean(),v.var(ddof=1),np.sqrt(np.mean(v*v)),rho,
                      len(v)*(1-rho)/(1+rho),*np.median(stats[key],axis=0)])

traj=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
for r in read('trajectory'):
    for m in list(r)[3:]:
        traj[m][r['family']][r['seed']].append(float(r[m]))
with open('results/alarms.csv','w') as stream:
    out=csv.writer(stream)
    out.writerow('method family threshold rate low high'.split())
    for m,families in traj.items():
        summarize(out,[m],{f:[max(t) for t in s.values()] for f,s in families.items()})
summary=defaultdict(list)
for r in read('optimization'):
    summary[(r['family'],r['method'],r['step'])].append([float(x) for x in list(r.values())[4:]])
with open('results/recovery.csv','w') as stream:
    out=csv.writer(stream)
    out.writerow('family method step cosine pair_error grad_norm cumulative_ms'.split())
    for key,vals in summary.items():
        assert len(vals)==20
        out.writerow([*key,*np.median(vals,axis=0)])
