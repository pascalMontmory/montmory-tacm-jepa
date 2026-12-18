"""Recompute the primary probe from saved weights without the PyTorch model."""
import csv
from pathlib import Path
import numpy as np
import torch
from scipy.special import expit
from scipy.stats import t

root=Path(__file__).parent
runs=np.genfromtxt(root/'runs.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
steps=np.genfromtxt(root/'steps.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
assert len(runs)==50 and len(steps)==15000
assert all(np.isfinite(steps[key]).all() for key in steps.dtype.names if key!='method')
assert np.allclose(steps['loss'],sum(steps[x] for x in ('mse','sig','bridge','lag')),atol=2e-6)


def validate(r):
    # Recover the exact test draws, then use NumPy affine layers, SiLU and QR.
    g=torch.Generator().manual_seed(int(r['seed'])+100000)
    x=torch.rand((6,6144,2),generator=g).numpy()
    state=np.hstack([x[0],x[1]])<.5
    future=np.where(x[5,:,0]<.9,1,-1)*np.where(state[:,2],1,-1)
    with np.load(root/f"{r['seed']}_{r['method']}.npz") as w:
        a=(state*2.-1)@w['encoder.0.weight'].T+w['encoder.0.bias']
        h=(a*expit(a))@w['encoder.2.weight'].T+w['encoder.2.bias']
    scale=max(.001,np.sqrt(h[:2048].var(0).mean()))
    design=np.column_stack([h+.1*scale*torch.randn((6144,4),generator=g).numpy(),np.ones(len(h))])
    q,u=np.linalg.qr(design[:2048])
    beta=np.linalg.solve(u,q.T@future[:2048])
    return np.mean((design[2048:]@beta>=0)==(future[2048:]>0))


groups={}
with (root/'summary.csv').open('w') as f:
    out=csv.writer(f,lineterminator='\n')
    metrics=list(runs.dtype.names[2:])
    out.writerow(['method',*metrics,'mean_grad','max_grad','bridge_fraction'])
    for name in ('bare','sig','sadl','lag1','contrast'):
        g=np.sort(runs[runs['method']==name],order='seed')
        assert list(g['seed'])==list(range(161000,161010))
        groups[name]=g
        s=steps[steps['method']==name]
        for r in g:
            assert np.array_equal(s['step'][s['seed']==r['seed']],np.arange(1,301))
            assert abs(validate(r)-r['h_future'])<=1/4096
        out.writerow([name,*[g[k].mean() for k in metrics],s['grad'].mean(),s['grad'].max(),s['active'].mean()])
with (root/'paired.csv').open('w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['reference','metric','contrast_minus_reference','lower','upper'])
    for name in ('bare','sig','sadl','lag1'):
        for metric in ('h_future','h_a','mse','z_future'):
            diff=groups['contrast'][metric]-groups[name][metric]
            delta=t.ppf(.975,9)*diff.std(ddof=1)/np.sqrt(10)
            out.writerow([name,metric,diff.mean(),diff.mean()-delta,diff.mean()+delta])
print('Checked 50 primary readouts and 15000 loss records.')
