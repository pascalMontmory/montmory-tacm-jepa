import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'

import csv
import itertools
import random
import sys
from pathlib import Path
import numpy as np


def words(n):
    return [''.join(b) for b in itertools.product('01', repeat=n)]


POOL = sum((words(n) for n in range(8)), [])
BASIS = POOL[:15]
INDEX = {w:i for i,w in enumerate(POOL)}
IDS = np.array([[[INDEX[p+b+s] for s in BASIS] for p in BASIS]
                for b in ('','0','1')])
LOC = [np.argwhere(IDS == i) for i in range(len(POOL))]
COUNTS = np.bincount(IDS.ravel())[:,None]
SIZES = (26,64,128,191,255)
SEEDS = range(2700,2720)
FIELDS = 'seed n method rank hidden hits8 hits16 hits32 hits64 success disagreements'.split()


class Stream:
    def __init__(self):
        self.blocks = np.full((3,15,75), .2)
        self.gram = self.blocks[0] @ self.blocks[0].T
        self.seen = set()

    def add(self, word, cls):
        i = INDEX[word]
        assert i not in self.seen
        self.seen.add(i)
        delta = np.eye(5)[cls] - .2
        for k,r,c in LOC[i]:
            col = slice(5*c,5*c+5)
            if k == 0:
                v = self.blocks[0,:,col] @ delta
                self.gram[r,:] += v
                self.gram[:,r] += v
                self.gram[r,r] += delta @ delta
            self.blocks[k,r,col] += delta


def complete(values, known):
    x = values.copy()
    for _ in range(40):
        joint = x[IDS].transpose(1,0,2,3).reshape(15,-1)
        u = np.linalg.svd(joint, full_matrices=False)[0][:,:5]
        projected = (u @ (u.T @ joint)).reshape(15,3,15,5).transpose(1,0,2,3)
        x.fill(0)
        np.add.at(x, IDS.ravel(), projected.reshape(-1,5))
        x /= COUNTS
        ordered = np.sort(x, axis=1)[:,::-1]
        thresholds = (ordered.cumsum(axis=1)-1)/np.arange(1,6)
        x = np.maximum(0, x-thresholds.max(axis=1,keepdims=True))
        x[known] = values[known]
    return x[IDS].reshape(3,15,75)


def extract(blocks, gram=None):
    h = blocks[0]
    if gram is None:
        u,d,_ = np.linalg.svd(h, full_matrices=False)
    else:
        vals, vecs = np.linalg.eigh(gram)
        u = vecs[:,::-1]
        d = np.sqrt(np.maximum(0, vals[::-1]))
    rank = min(5, int((d > d[0]*1e-7).sum()))
    p = u[:,:rank]*np.sqrt(d[:rank])
    left = np.linalg.pinv(p)
    s = left @ h
    return p[0], left @ blocks[1:] @ np.linalg.pinv(s), s[:,:5]


def evaluate(model, bits):
    start, a, read = model
    states = np.tile(start, (bits.shape[1],1))
    for b in bits:
        states = np.where((b < 0)[:,None], states,
                          np.where((b == 0)[:,None], states @ a[0], states @ a[1]))
    out = states @ read
    assert np.isfinite(out).all()
    # Resolve numerical ties in favour of the smallest class.
    return (out >= out.max(axis=1,keepdims=True)-1e-10).argmax(1)


def tests():
    rng = random.Random(2600)
    groups = [POOL, words(8)]
    for n in (16,32,64):
        groups.append([format(rng.getrandbits(n),f'0{n}b') for _ in range(1024)])
    return [(np.array([[int(b) for b in w]+[-1]*(max(map(len,g))-len(w))
                        for w in g]).T, np.array([int(w or '0',2)%5 for w in g]))
            for g in groups]


def experiment():
    groups = tests()
    for seed in SEEDS:
        order = list(range(255))
        random.Random(seed).shuffle(order)
        stream = Stream()
        values = np.full((255,5), .2)
        known = np.zeros(255,dtype=bool)
        for n,i in enumerate(order,1):
            cls = groups[0][1][i]
            stream.add(POOL[i], cls)
            known[i] = True
            values[i] = np.eye(5)[cls]
            if n not in SIZES:
                continue
            batch = values[IDS].reshape(3,15,75)
            np.testing.assert_allclose(stream.blocks, batch, atol=1e-13)
            np.testing.assert_allclose(stream.gram, batch[0] @ batch[0].T, atol=1e-11, rtol=0)
            methods = [('batch',extract(batch)), ('stream',extract(stream.blocks,stream.gram)),
                       ('completion',extract(complete(values,known)))]
            for method,model in methods:
                preds = [evaluate(model,bits) for bits,_ in groups]
                if method == 'batch':
                    reference = preds
                hits = [int((p==y).sum()) for p,(_,y) in zip(preds[1:],groups[1:])]
                hidden = int((preds[0][~known]==groups[0][1][~known]).sum())
                diff = sum(int((a!=b).sum()) for a,b in zip(preds,reference))
                ok = int(all(h >= .99*len(g[1]) for h,g in zip(hits,groups[1:])))
                yield [seed,n,method,len(model[0]),hidden,*hits,ok,diff]


if __name__ == '__main__':
    with Path(sys.argv[1]).open('x') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(experiment())
