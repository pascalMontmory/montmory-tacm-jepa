import csv
import itertools
import random
import sys
from pathlib import Path
from time import perf_counter as clock

import torch
from torch.nn.functional import cross_entropy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm01.run import Decoder, T, loss
from experiments.lm02.run import corpus
from experiments.lm03.run import rank_windows, gradient

MODES = ('iid16', 'iid12', 'equal', 'quota')
EQUAL = (3, 3, 3, 3)
QUOTAS = [(a, b-a, c-b, 12-c) for a, b, c in itertools.combinations(range(1, 12), 3)]


def score(var, ns):
    return sum(v/(16*n) for v, n in zip(var, ns))


def allocate(var):
    return min(QUOTAS, key=lambda ns: score(var, ns))


def draws(steps, width, seed, shape):
    return torch.randint(width, (steps, *shape), generator=torch.Generator().manual_seed(seed))


def stratified(order, offsets, ns):
    ids = torch.cat([order[i, offsets[:, i, :n]] for i, n in enumerate(ns)], dim=1)
    weights = torch.tensor([1/(4*n) for n in ns for _ in range(n)])
    return ids, weights


def estimate(model, windows, order, seed):
    sample = draws(4, order.shape[1], seed+3000, (18,))
    var = []
    for group, offsets in zip(order, sample):
        vectors = []
        for batch in windows[group[offsets]]:
            gradient(model, batch.unsqueeze(0))
            vectors.append(torch.cat([p.grad.flatten() for p in model.parameters()
                                      if p.grad is not None]))
        var.append(torch.stack(vectors).double().var(0, unbiased=True).sum().item())
    model.zero_grad(set_to_none=True)
    return var


def update(model, opt, batches, weights):
    for batch in batches:
        opt.zero_grad(set_to_none=True)
        scores = model.head[0](model(batch[:, :-1]))
        ce = cross_entropy(scores.transpose(1, 2), batch[:, 1:], reduction='none')
        (ce.mean(1) @ weights).backward()
        opt.step()


def train(mode, v, windows, train_ids, test, seed):
    torch.manual_seed(seed)
    model = Decoder(v)
    opt = torch.optim.AdamW(model.parameters(), lr=.003)
    pilot = sorting = 0.
    ns, var = ['']*4, ['']*4
    start = clock()
    if mode.startswith('iid'):
        size = int(mode[3:])
        ids = draws(600, len(windows), seed+1000, (16,))[:, :size]
        update(model, opt, windows[ids], torch.full((size,), 1/size))
        targets = ids.numel()*T
    else:
        order = rank_windows(train_ids).view(4, -1)
        sorting = clock()-start
        offsets = draws(600, order.shape[1], seed+2000, (4, 9))
        ids, weights = stratified(order, offsets[:100], EQUAL)
        update(model, opt, windows[ids], weights)
        targets = ids.numel()*T
        ns, stop = EQUAL, 600
        if mode == 'quota':
            before = clock()
            var = estimate(model, windows, order, seed)
            ns = allocate(var)
            stop = 594
            targets += 4*18*T
            pilot = clock()-before
        ids, weights = stratified(order, offsets[100:stop], ns)
        update(model, opt, windows[ids], weights)
        targets += ids.numel()*T
    duration = clock()-start
    model.eval()
    with torch.no_grad():
        nll = sum(len(x)*loss(model, model(x[:, :-1]), x, 0).item()
                  for x in test.split(32))/len(test)
    return [targets, nll, duration, sorting, pilot, *ns, *var]


def trial(lang, path, seed):
    v, train_ids, _, test = corpus(lang, path)
    windows = train_ids.unfold(0, T+1, 1)
    windows = windows[:len(windows)//16*16]
    test = test.unfold(0, T+1, T)
    for mode in random.Random(seed).sample(MODES, len(MODES)):
        result = train(mode, v, windows, train_ids, test, seed)
        csv.writer(sys.stdout, lineterminator='\n').writerow([lang, seed, mode, *result])
        sys.stdout.flush()


if __name__ == '__main__':
    torch.set_num_threads(1)
    for lang, path in zip(('en', 'fr'), sys.argv[2:], strict=True):
        trial(lang, path, int(sys.argv[1]))
