import csv
import hashlib
import random
import sys
from pathlib import Path
from time import perf_counter as clock

import torch
from torch.nn.functional import cross_entropy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm01.run import Decoder, T

SHA = {'en': '86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed',
       'fr': 'a5de514ba7b9f2e1790e7e259c4e8b7a35ae1d29e4bf9a5f8767039c58b80503'}


def corpus(lang, path):
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA[lang]
    text = raw.decode().replace('\r\n', '\n')
    if lang == 'fr':
        text = text.split('*** START OF')[1].split('\n', 1)[1].split('*** END OF')[0]
    a, b = len(text)*8//10, len(text)*9//10
    vocab = {c: i for i, c in enumerate(sorted(set(text[:a])))}
    x = torch.tensor([vocab.get(c, len(vocab)) for c in text])
    return len(vocab)+1, x[:a], x[a:b], x[b:]


def contexts(x, v):
    return x[..., :-2]*v + x[..., 1:-1]


def counts(x, v):
    idx = contexts(x, v)*v + x[..., 2:]
    return torch.bincount(idx.flatten(), minlength=v**3).reshape(v*v, v).float()


def frequencies(n):
    total = n.sum(1, keepdim=True)
    return torch.where(total > 0, n/total.clamp_min(1), 1/n.shape[1])


def calibrate(q, cal):
    v = q.shape[1]
    d = q.double() - 1/v
    n = counts(cal, v).double()
    # Contract over all positions and all possible target characters.
    c = ((n - n.sum(1, keepdim=True)/v)*d).sum().item()
    s = (n.sum(1)*d.square().sum(1)).sum().item()
    return c/s if s > 0 else 0.


def prior(mode, n, q, b):
    v = q.shape[1]
    if mode == 'backoff':
        big = n.view(v, v, v).sum(0) + 1
        return ((n + 10*frequencies(big).repeat(v, 1))/(n.sum(1, keepdim=True)+10)).log()
    return (b*q+(1-b)/v).log()


def logits(model, batch, table):
    scores = model.head[0](model(batch[:, :-1]))
    if table is not None:
        scores[:, 1:] += table[contexts(batch, table.shape[1])]
    return scores


def trial(lang, path, seed):
    v, train, cal, test = corpus(lang, path)
    windows = train.unfold(0, T+1, 1)
    g = torch.Generator().manual_seed(seed+1000)
    batches = windows[torch.randint(len(windows), (400, 16), generator=g)]
    test = test.unfold(0, T+1, T)
    start = clock()
    n = counts(batches, v)
    q = frequencies(n)
    prep = clock()-start
    start = clock()
    raw = calibrate(q, cal)
    fit = clock()-start
    modes = ['plain', 'fixed', 'fit', 'backoff']
    random.Random(seed).shuffle(modes)
    for mode in modes:
        b = .9 if mode == 'fixed' else min(.999, max(0., raw))
        start = clock()
        table = None if mode == 'plain' else prior(mode, n, q, b)
        setup = 0 if table is None else clock()-start+prep+(fit if mode == 'fit' else 0)
        torch.manual_seed(seed)
        model = Decoder(v)
        opt = torch.optim.AdamW(model.parameters(), lr=.003)
        start = clock()
        for batch in batches:
            opt.zero_grad(set_to_none=True)
            out = logits(model, batch, table)
            cross_entropy(out.flatten(0, 1), batch[:, 1:].flatten()).backward()
            opt.step()
        elapsed = clock()-start
        model.eval()
        with torch.no_grad():
            out = torch.cat([logits(model, t, table) for t in test.split(32)])
            y = test[:, 1:]
            loss = cross_entropy(out.flatten(0, 1), y.flatten()).item()
            acc = (out.argmax(-1) == y).float().mean().item()
            alone = ''
            if table is not None:
                base = torch.zeros_like(out)
                base[:, 1:] = table[contexts(test, v)]
                alone = cross_entropy(base.flatten(0, 1), y.flatten()).item()
        csv.writer(sys.stdout, lineterminator='\n').writerow(
            [lang, seed, mode, v, y.numel(), raw, loss, acc, alone, setup, elapsed])
        sys.stdout.flush()


if __name__ == '__main__':
    torch.set_num_threads(1)
    for lang, path in zip(('en', 'fr'), sys.argv[2:], strict=True):
        trial(lang, path, int(sys.argv[1]))
