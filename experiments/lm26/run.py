import os
for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[name] = '1'

import csv
import itertools
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

torch.set_num_threads(1)
torch.set_default_dtype(torch.float64)


def words(n):
    return [''.join(bits) for bits in itertools.product('01', repeat=n)]


def data():
    rng = random.Random(2600)
    train = sum((words(n) for n in range(8)), [])
    tests = {8: words(8)}
    for n in (16,32,64):
        tests[n] = [format(rng.getrandbits(n), f'0{n}b') for _ in range(1024)]
    return {'train': train, **tests}


def label(s):
    return int(s or '0', 2) % 5


def spectral(labels, cap):
    basis = sum((words(n) for n in range(4)), [])
    def hankel(mid):
        idx = [[labels[p+mid+s] for s in basis] for p in basis]
        return np.eye(5)[idx].reshape(len(basis), -1)
    h = hankel('')
    u, d, vt = np.linalg.svd(h, full_matrices=False)
    r = min(cap, int((d > d[0]*1e-12).sum()))
    p = u[:, :r]*np.sqrt(d[:r])
    s = np.sqrt(d[:r,None])*vt[:r]
    left, right = np.linalg.pinv(p), np.linalg.pinv(s)
    a = np.stack([left @ hankel(bit) @ right for bit in '01'])
    return p[0].copy(), a, s[:, :5].copy()


def predict(params, strings):
    start, trans, read = params
    def one(word):
        state = start
        for bit in word:
            state = state @ trans[int(bit)]
        return state @ read
    return np.array([one(w) for w in strings])


class Recurrent(nn.Module):
    def __init__(self, kind):
        super().__init__()
        self.initial = nn.Parameter(torch.randn(5)*.4)
        if kind == 'gru':
            self.cell = nn.GRUCell(2, 5)
            self.read = nn.Linear(5, 5)
        else:
            self.cell = None
            self.trans = nn.Parameter(torch.randn(2, 5, 5)/5**.5)
            self.read = nn.Linear(5, 5, bias=False)

    def forward(self, bits, lengths):
        h = self.initial.expand(len(lengths), -1)
        for t, bit in enumerate(bits):
            if self.cell is None:
                new = torch.bmm(h[:,None,:], self.trans[bit]).squeeze(1)
            else:
                new = self.cell(torch.eye(2)[bit], h)
            h = torch.where((lengths > t)[:,None], new, h)
        return self.read(h)


def pack(strings):
    n = max(map(len, strings))
    bits = torch.tensor([list(map(int, w.ljust(n,'0'))) for w in strings])
    return bits.T, torch.tensor(list(map(len, strings)))


def fit(kind, seed, labels, objective=nn.functional.cross_entropy):
    torch.manual_seed(seed)
    net = Recurrent(kind)
    inputs = pack(labels)
    target = torch.tensor(list(labels.values()))
    opt = torch.optim.Adam(net.parameters(), lr=.01)
    for _ in range(1000):
        opt.zero_grad()
        loss = objective(net(*inputs), target)
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.)
        opt.step()
    return net.requires_grad_(False)


def main(out):
    sets = data()
    labels = {s: label(s) for s in sets['train']}
    out.mkdir()
    with (out/'results.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['method','cap','seed','parameters','seconds',*sets])
        jobs = [('svd',cap,-1) for cap in (2,4,5,8)]
        jobs += [(kind,5,k) for kind in ('bilinear','gru') for k in range(5)]
        for kind, cap, seed in jobs:
            start = time.perf_counter()
            if kind == 'svd':
                params = spectral(labels, cap)
                elapsed = time.perf_counter()-start
                count = sum(x.size for x in params)
                infer = lambda w: predict(params, w)
                if cap == 5:
                    np.savez(out/'model.npz', initial=params[0], tensor=params[1], read=params[2])
            else:
                net = fit(kind, seed, labels)
                elapsed = time.perf_counter()-start
                count = sum(x.numel() for x in net.parameters())
                infer = lambda w: net(*pack(w)).numpy()
            row = [kind, cap, seed, count, round(elapsed,6)]
            for strings in sets.values():
                scores = infer(strings)
                assert np.isfinite(scores).all()
                row.append(int((scores.argmax(1) == list(map(label, strings))).sum()))
            writer.writerow(row)
            f.flush()
            print(row, flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
