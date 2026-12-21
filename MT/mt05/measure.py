"""MT-05. Learn four operators from binary supervision on separated examples."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'

import csv
import itertools
from pathlib import Path
import random
import sys
import numpy as np


ALPHABET = 'ABXY'
FIELDS = ('seed depth words rank method pair_hits sensitive both long_hits '
          'positive tp tn alt_hits disagreements').split()


def task(seed):
    rng = random.Random(seed)
    def draw():
        return tuple(rng.sample(range(5), 5))
    a = (1,2,3,4,0)
    b = draw()
    banned = {tuple(range(5)),a,b}
    while True:
        x,y = draw(),draw()
        if x not in banned and y not in banned and any(x[y[q]]!=y[x[q]] for q in range(5)):
            return dict(zip(ALPHABET,(a,b,x,y)))


def rule(edges,word):
    q = 0
    for c in word:
        q = edges[c][q]
    return int(q==0)


def flip(word):
    return 'X' in word and 'Y' in word and word.index('X')<word.index('Y')


def anchors(n):
    return [''.join(t) for t in itertools.product('AB',repeat=n)]


def training(depth):
    basis = sum((anchors(n) for n in range(depth+1)),[])
    index = {}
    blocks = np.array([[[index.setdefault(p+b+s,len(index)) for s in basis]
                        for p in basis] for b in ['',*ALPHABET]])
    assert all(w.count('X')+w.count('Y')<=1 for w in index)
    return list(index),blocks


def tests():
    pairs = [p+b+s for p in anchors(4) for s in anchors(4) for b in ('XY','YX')]
    rng = random.Random(5200)
    large = {}
    while len(large)<1024:
        w = ''.join(rng.choices(ALPHABET,k=32))
        if min(w.count('X'),w.count('Y'))>=2:
            large[w] = None
    return pairs,list(large)


def fit(blocks,cap=None):
    u,d,vt = np.linalg.svd(blocks[0],full_matrices=False)
    r = int((d>d[0]*1e-10).sum())
    if cap is not None:
        r = min(cap,r)
    scale = np.sqrt(d[:r])
    a = (u[:,:r].T/scale[:,None]) @ blocks[1:] @ (vt[:r].T/scale)
    return u[0,:r]*scale,a,vt[:r,0]*scale


def predict(model,ids):
    h,a,w = model
    states = np.tile(h,(ids.shape[1],1))
    for symbols in ids:
        states = (states[:,None,:] @ a[symbols])[:,0,:]
    scores = states @ w
    assert np.isfinite(scores).all()
    return scores>=.5


def experiment(seeds):
    groups = tests()
    test = groups[0]+groups[1]
    assert len(set(test))==1536
    ids = [np.array([[ALPHABET.index(c) for c in w] for w in g]).T for g in groups]
    change = np.array(list(map(flip,test)))
    sets = {d:training(d) for d in (2,3,4)}
    for seed in seeds:
        edges = task(seed)
        truth = np.array([rule(edges,w) for w in test],dtype=bool)
        sensitive = truth[:512:2]!=truth[1:512:2]
        long = truth[512:]
        for depth,(words,index) in sets.items():
            assert set(words).isdisjoint(test)
            labels = np.array([rule(edges,w) for w in words],dtype=float)
            assert np.array_equal(labels,np.logical_xor(labels,list(map(flip,words))))
            blocks = labels[index]
            h,a,w = fit(blocks)
            merged = a.copy()
            merged[2:] = a[2:].mean(axis=0)
            for name,model in [('spectral',(h,a,w)),('merged',(h,merged,w)),
                               ('cap3',fit(blocks,3)),('negative',None)]:
                pred = (np.concatenate([predict(model,g) for g in ids])
                        if model else np.zeros_like(truth))
                good = pred==truth
                both = good[:512:2]&good[1:512:2]&sensitive
                yield [seed,depth,len(words),len(model[0]) if model else 0,name,
                       good[:512].sum(),sensitive.sum(),both.sum(),good[512:].sum(),
                       long.sum(),(good[512:]&long).sum(),(good[512:]&~long).sum(),
                       (pred==(truth^change)).sum(),change.sum()]


if __name__ == '__main__':
    with Path(sys.argv[1]).open('x') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(experiment(range(5100,5200)))
