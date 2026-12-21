"""Estimate hidden dimension from binary observations alone."""
import os
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[name] = '1'

import csv
import random
import sys
from pathlib import Path
import numpy as np


def words(n):
    return [format(i, f'0{n}b') for i in range(2**n)] if n else ['']


def fit(samples, depth, cap=None):
    basis = sum((words(n) for n in range(depth+1)), [])
    def block(mid):
        return np.array([[samples[p+mid+s] for s in basis] for p in basis], dtype=float)
    u,d,vt = np.linalg.svd(block(''), full_matrices=False)
    rank = int((d > d[0]*1e-10).sum())
    if cap is not None:
        rank = min(rank, cap)
    if not rank:
        raise ValueError('No positive observation in Hankel matrix')
    scale = np.sqrt(d[:rank])
    left = u[:,:rank].T / scale[:,None]
    right = vt[:rank].T / scale
    trans = left @ np.stack([block('0'),block('1')]) @ right
    return u[0,:rank]*scale, trans, vt[:rank,0]*scale


def predict(model,bits):
    h,a,w = model
    states = np.tile(h,(bits.shape[1],1))
    for bit in bits:
        states = np.where(bit[:,None],states @ a[1],states @ a[0])
    scores = states @ w
    assert np.isfinite(scores).all()
    return scores >= .5


def label(task,k,s):
    value = s.count('1') if task=='ones' else int(s or '0',2)
    return int(value%k == 0)


def experiment(extra=False):
    rng = random.Random(4300)
    tests = [words(12), [format(rng.getrandbits(64),'064b') for _ in range(1024)]]
    inputs = [np.array([list(w) for w in group]).T == '1' for group in tests]
    for task, periods in [('ones', range(2,7)), ('binary', (3,5))]:
        for k in periods:
            truth = [np.array([label(task,k,w) for w in group]) for group in tests]

            def record(samples,depth,method,seed):
                model = fit(samples,depth,2 if method=='cap2' else None)
                hits = [int((predict(model,x)==y).sum()) for x,y in zip(inputs,truth)]
                return task,k,depth,len(samples),method,seed,len(model[0]),*hits

            clean = {}
            for depth in range(1,6):
                for n in range(0 if depth==1 else 2*depth,2*depth+2):
                    clean.update((w,label(task,k,w)) for w in words(n))
                for method in (() if extra else ('auto','cap2')):
                    yield record(clean,depth,method,-1)
            for seed in range(4400,4420):
                noisy = clean.copy()
                for w in random.Random(seed).sample(list(clean),41 if extra else 20):
                    noisy[w] ^= 1
                yield record(noisy,5,'noise41' if extra else 'noise',seed)


if __name__ == '__main__':
    with Path(sys.argv[1]).open('x') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow('task k depth n method seed rank hits12 hits64'.split())
        writer.writerows(experiment(sys.argv[2:] == ['--extra']))
