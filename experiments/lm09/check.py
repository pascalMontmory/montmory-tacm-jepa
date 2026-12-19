import csv
import math
import sys
from pathlib import Path
from statistics import median

import torch
from head import objective


def unit():
    torch.manual_seed(909)
    for dtype in (torch.float64, torch.float32):
        h = torch.randn(3, 11, 13, dtype=dtype, requires_grad=True)
        w = torch.randn(41, 13, dtype=dtype, requires_grad=True)
        y = torch.randint(0,len(w),(3,11))
        y[:,1::3] = -100
        assert (y!=-100).sum()%8 != 0
        def values(mode):
            loss = .7*objective(h,w,y,mode,chunk=8)
            return loss,*torch.autograd.grad(loss,(h,w))
        base = values('dense')
        for mode in ('select','block'):
            got = values(mode)
            for x,z in zip(got, base):
                torch.testing.assert_close(x,z)
            assert not got[1][y==-100].count_nonzero()
    # Finite differences on both inputs, without relying on dense CE backward.
    h = torch.randn(5, 3, dtype=torch.float64, requires_grad=True)
    w = torch.randn(7, 3, dtype=torch.float64, requires_grad=True)
    targets = torch.tensor([2,-100,4,-100,6])
    assert torch.autograd.gradcheck(
        lambda a,b: objective(a,b,targets,'block',chunk=2), (h,w))
    print('Finite differences, irregular mask, partial block, scaling and precisions OK')


def report(folder, name):
    print(name)
    with open(folder/name) as f:
        steps = list(csv.DictReader(f))
    with open(folder/'gradients.csv') as f:
        grads = list(csv.DictReader(f))
    assert len(steps)==30
    if name=='reverse.csv':
        with open(folder/'steps.csv') as f:
            primary = list(csv.DictReader(f))
        def key(r):
            return r['active'],r['mode'],r['step']
        assert [key(r)[:2] for r in steps] == [key(r)[:2] for r in reversed(primary)]
        by_key = {key(r):float(r['loss']) for r in primary}
        assert all(abs(float(r['loss'])-by_key[key(r)]) <= .00001 for r in steps)
    def subset(rows,n,m):
        return [r for r in rows if int(r['active'])==n and r['mode']==m]
    for n in (128,512):
        for m in (('dense','select','block') if n==128 else ('dense','block')):
            rows = subset(steps,n,m)
            assert [int(r['step']) for r in rows] == list(range(6))
            assert all(math.isfinite(float(r['loss'])) and float(r['seconds'])>0 for r in rows)
            sec = median(float(r['seconds']) for r in rows[1:])
            rss = max(int(r['peak_kib']) for r in rows)/1024
            if m=='dense':
                ref_time,ref_rss = sec,rss
                ref = [float(r['loss']) for r in rows]
            else:
                g = subset(grads,n,m)
                assert len(set(r['name'] for r in g)) == len(g)
                assert sum(int(r['numel']) for r in g) == 134515008
                rel = math.sqrt(sum(float(r['error_norm'])**2 for r in g)/
                                sum(float(r['ref_norm'])**2 for r in g))
                loss_err = max(abs(float(r['loss'])-float(r['ref_loss'])) for r in g)
                assert rel<=.0001 and loss_err<=.00001
                print('relative gradient error',rel,'loss error',loss_err,
                      'max training loss gap',max(abs(float(r['loss'])-v) for r,v in zip(rows,ref)))
            print(n,m,'seconds',round(sec,5),'MiB',round(rss,2),
                  'reductions %',round(100*(1-sec/ref_time),3),round(100*(1-rss/ref_rss),3))


if __name__ == '__main__':
    torch.set_num_threads(1)
    unit()
    for name in ('steps.csv','reverse.csv'):
        report(Path(sys.argv[1]),name)
