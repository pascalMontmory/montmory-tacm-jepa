"""MT-04. Continual fitting in a common space of suffix responses."""
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'

import csv
import random
import sys
from pathlib import Path
import numpy as np


TASKS = ('ones2','ones3','ones4','ones5','ones6','binary3','binary5')
PREFIX = [''] + [f'{i:0{n}b}' for n in range(1,6) for i in range(2**n)]
SUFFIX = PREFIX + ['1'*n for n in range(6,12)]
FIELDS = 'order phase method task rank bytes hits24 hits64 diff24 diff64'.split()


def orders():
    for seq in (TASKS, TASKS[::-1]):
        for i in range(len(seq)):
            yield seq[i:]+seq[:i]


def label(task,word):
    value = word.count('1') if task.startswith('ones') else int(word or '0',2)
    return int(value % int(task[-1]) == 0)


def observation(task, suffix=SUFFIX):
    queries = [[[p+b+s for s in suffix] for p in PREFIX] for b in ('','0','1')]
    samples = {w:label(task,w) for w in {w for block in queries for row in block for w in row}}
    return np.array([[[samples[w] for w in row] for row in block] for block in queries],
                    dtype=float), len(samples)


class Memory:
    def __init__(self,width):
        self.products = np.zeros((3,width,width))
        self.starts = []

    def add(self, blocks, replace=False):
        if replace:
            self.products.fill(0)
        self.products += blocks[0].T @ blocks
        self.starts.append(blocks[0,0].copy())

    def size(self):
        return self.products.nbytes + sum(h.nbytes for h in self.starts)

    def model(self,cap=None):
        d,v = np.linalg.eigh(self.products[0])
        r = int((d > d[-1]*1e-10).sum())
        if cap is not None:
            r = min(r,cap)
        basis = v[:,-r:]
        trans = (basis.T @ self.products[1:] @ basis) / d[-r:,None]
        return np.array(self.starts) @ basis, trans, basis[0]


def batch(history):
    blocks = np.concatenate(history,axis=1)
    u,d,vt = np.linalg.svd(blocks[0],full_matrices=False)
    r = int((d > d[0]*1e-5).sum())
    basis = vt[:r].T
    trans = (u[:,:r].T @ blocks[1:] @ basis) / d[:r,None]
    return np.array([b[0,0] for b in history]) @ basis, trans, basis[0]


def predict(model,bits):
    starts,a,read = model
    # Multiply backward to evaluate every starting vector at once.
    state = np.tile(read,(bits.shape[1],1))
    for bit in bits[::-1]:
        state = np.where(bit[:,None],state @ a[1].T,state @ a[0].T)
    scores = starts @ state.T
    assert np.isfinite(scores).all()
    return scores >= .5


def experiment(suffix=SUFFIX):
    rng = random.Random(4500)
    words = [f'{rng.getrandbits(n):0{n}b}' for n in (24,64) for _ in range(1024)]
    bits = np.array([list(w.zfill(64)) for w in words]).T == '1'
    tests = [bits[-24:,:1024], bits[:,1024:]]
    target = {t:np.array([label(t,w) for w in words]) for t in TASKS}
    for order,seq in enumerate(orders()):
        memory = Memory(len(suffix))
        last = Memory(len(suffix))
        history = []  # Only the batch baseline reads this list.
        for phase,task in enumerate(seq,1):
            blocks,n = observation(task,suffix)
            if order==0 and phase==1:
                print('distinct labels per phase',n,flush=True)
            memory.add(blocks)
            last.add(blocks,replace=True)
            history.append(blocks)
            methods = [('batch',batch(history),sum(h.nbytes for h in history)),
                       ('stream',memory.model(),memory.size()),
                       ('cap6',memory.model(6),memory.size()),
                       ('latest',last.model(),last.size())]
            for method,model,size in methods:
                guesses = np.hstack([predict(model,x) for x in tests])
                if method=='batch':
                    reference = guesses
                for j,t in enumerate(seq[:phase]):
                    hits = (guesses[j]==target[t]).reshape(2,-1).sum(axis=1)
                    diff = (guesses[j]!=reference[j]).reshape(2,-1).sum(axis=1)
                    yield order,phase,method,t,len(model[2]),size,*hits,*diff


if __name__ == '__main__':
    with Path(sys.argv[1]).open('x') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(experiment(PREFIX if sys.argv[2:] == ['--short'] else SUFFIX))
