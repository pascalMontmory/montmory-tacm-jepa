import csv
import random
import sys
from pathlib import Path
from time import perf_counter as clock

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm01.run import Decoder, T, loss
from experiments.lm02.run import corpus

B = 16
MODES = ('iid', 'position', 'rarity')


def rank_windows(train):
    counts = torch.bincount(train).double()
    surprise = -(counts[train] / len(train)).log()
    prefix = surprise.cumsum(0)
    scores = (prefix[T:] - prefix[:-T]) / T
    return scores[:len(scores)//B*B].argsort(stable=True)


def sample(mode, size, steps, seed, order):
    width = size // B
    gen = torch.Generator().manual_seed(seed)
    offset = torch.randint(width, (steps, B), generator=gen)
    group = torch.randint(B, offset.shape, generator=gen) if mode == 'iid' else torch.arange(B)
    index = group * width + offset
    return order[index] if mode == 'rarity' else index


def gradient(model, batch):
    model.zero_grad(set_to_none=True)
    loss(model, model(batch[:, :-1]), batch, 0).backward()


def probe(model, windows, order, seed):
    traces = []
    for mode in MODES:
        ids = sample(mode, len(windows), 64, seed, order)
        grads = []
        for batch in windows[ids]:
            gradient(model, batch)
            grads.append(torch.cat([p.grad.flatten() for p in model.parameters()
                                    if p.grad is not None]))
        traces.append(torch.stack(grads).double().var(0, unbiased=True).sum().item())
    model.zero_grad(set_to_none=True)
    return traces


def trial(lang, path, seed):
    v, train, _, test = corpus(lang, path)
    windows = train.unfold(0, T+1, 1)
    windows = windows[:len(windows)//B*B]
    test = test.unfold(0, T+1, T)
    start = clock()
    order = rank_windows(train)
    sort = clock()-start
    for mode in random.Random(seed).sample(MODES, len(MODES)):
        torch.manual_seed(seed)
        model = Decoder(v)
        opt = torch.optim.AdamW(model.parameters(), lr=.003)
        start = clock()
        ids = sample(mode, len(windows), 600, seed+1000, order)
        batches = windows[ids]
        setup = clock()-start + (sort if mode == 'rarity' else 0)
        elapsed = 0.
        for start_step, stop in ((0, 200), (200, 600)):
            start = clock()
            for batch in batches[start_step:stop]:
                gradient(model, batch)
                opt.step()
            elapsed += clock()-start
            if mode == 'iid':
                traces = probe(model, windows, order, seed+10000+stop)
                print(lang, seed, stop, *traces, sep=',', file=sys.stderr, flush=True)
        model.eval()
        with torch.no_grad():
            nll = sum(len(x)*loss(model, model(x[:, :-1]), x, 0).item()
                      for x in test.split(32))/len(test)
        csv.writer(sys.stdout, lineterminator='\n').writerow(
            [lang, seed, mode, nll, setup, elapsed])
        sys.stdout.flush()


if __name__ == '__main__':
    torch.set_num_threads(1)
    for lang, path in zip(('en', 'fr'), sys.argv[2:], strict=True):
        trial(lang, path, int(sys.argv[1]))
