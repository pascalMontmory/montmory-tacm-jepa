import csv, time, math
from baselines.core import *
from regularizers.moments import moment,spectral,radial

torch.manual_seed(29)
a=torch.nn.functional.normalize(torch.randn(16,8))
full,exc=sadl(a),sadl(a,True)


def project(h):
    return (h-h.mean(0))/h.std(0,correction=0).clamp_min(1e-6)


def measure(h,z):
    args=h[:,None],z[None]
    return [float(sig(z,a)),float(1-h.var(0,correction=0).mean()/h.square().mean()),
            float(full(*args)['rvp_loss']),float(exc(*args)['rvp_loss']),float(moment(h))]


with open('results/trajectory.csv','w') as file:
    writer=csv.writer(file)
    writer.writerow('family seed step sig energy sadl exc moment ema markov'.split())
    for f in ('cal','null','ramp','alignment','endpoint','transient'):
        for j in range(199 if f=='cal' else 100):
            seed=(10000 if f=='cal' else 20000)+j
            gen=torch.Generator().manual_seed(seed)
            post=.05
            ema=0.
            for i in range(10):
                h=torch.randn(32,8,generator=gen)
                z=project(h)
                if f=='ramp': h+=.05*max(0,i-1)
                if f=='transient' and i==5: h+=.23
                if f=='alignment' and i>=3: z=z.roll(1,0)
                if f=='endpoint' and i>=3: z*=.6
                scores=measure(h,z)
                # Synthetic hidden-state filter, heuristic likelihood ratio.
                ema=.65*ema+.35*scores[-1]
                prior=.05+.85*post
                odds=prior/(1-prior)*math.exp(20*(scores[-1]-.12))
                post=odds/(1+odds)
                writer.writerow([f,seed,i,*scores,ema,post])

with open('results/optimization.csv','w') as file:
    writer=csv.writer(file)
    writer.writerow('family seed method step cosine pair_error grad_norm cumulative_ms'.split())
    for f in ('offset','partial','zero'):
        for j in range(20):
            seed=40000+j
            g=torch.Generator().manual_seed(seed)
            x=torch.randn(32,8,generator=g)
            if f=='offset': x+=2
            if f=='partial': x[:,:4]*=.1
            if f=='zero': x.zero_()
            for name in ('sig','sadl','exc','moment','hybrid','feedback','spectral','radial'):
                h=x.clone().requires_grad_()
                opt=torch.optim.Adam([h],lr=.04)
                post=.05
                elapsed=0
                for i in range(51):
                    start=time.perf_counter()
                    z=project(h)
                    loss=.03*sig(z,a)
                    if name in ('sadl','exc','hybrid','feedback'):
                        loss=(exc if name=='exc' else full)(h[:,None],z[None])['loss']
                    if name in ('hybrid','moment','feedback'):
                        m=moment(h)
                        if name=='feedback':
                            prior=.05+.85*post
                            odds=prior/(1-prior)*math.exp(min(40,20*(m.detach().item()-.12)))
                            post=odds/(1+odds)
                        loss=loss+.01*m*(post if name=='feedback' else 1)
                    if name=='spectral': loss=loss+.01*spectral(h)
                    if name=='radial': loss=loss+.01*radial(h)
                    opt.zero_grad()
                    loss.backward()
                    assert h.grad.isfinite().all()
                    elapsed+=time.perf_counter()-start
                    if i%10==0:
                        with torch.no_grad():
                            u=torch.nn.functional.normalize(h)
                            cos=(u@u.T).triu(1).sum()/496
                            # Median distance compared with N(0,I) pair distance
                            from scipy.stats import chi2
                            err=abs(torch.pdist(h).median().item()-np.sqrt(2*chi2.ppf(.5,8)))
                            writer.writerow([f,seed,name,i,cos.item(),err,h.grad.norm().item(),elapsed*1000])
                    start=time.perf_counter()
                    if i<50: opt.step()
                    elapsed+=time.perf_counter()-start
