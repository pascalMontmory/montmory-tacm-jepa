import csv
import random
import sys
from pathlib import Path
from time import perf_counter as clock

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm01.run import Decoder, T, loss
from experiments.lm02.run import corpus
from experiments.lm03.run import gradient
from experiments.lm04.run import draws, update

MODES = ('full', 'short', 'random', 'match')


def hist(x, vocab):
    y = x[..., 1:]
    return torch.zeros(*y.shape[:-1], vocab).scatter_add_(
        -1, y, torch.ones_like(y, dtype=torch.float))


def greedy(features):
    # Rows are candidates. Mask the diagonal and both endpoints after each choice.
    norm = features.square().sum(-1)
    cost = norm[:, :, None] + norm[:, None, :] - 2*features.bmm(features.transpose(1, 2))
    cost.diagonal(dim1=1, dim2=2).fill_(torch.inf)
    rows = torch.arange(len(cost))
    free = torch.ones_like(norm, dtype=torch.bool)
    pairs = []
    for _ in range(4):
        index = cost.flatten(1).argmin(1)
        pair = torch.stack((index//16, index%16), 1)
        free[rows[:, None], pair] = False
        cost[rows[:, None], pair, :] = torch.inf
        cost[rows[:, None], :, pair] = torch.inf
        pairs.append(pair)
    return torch.stack(pairs, 1), free.nonzero()[:, 1].view(-1, 8)


def select(mode, candidates, vocab, seed):
    if mode in ('full', 'short'):
        n = 16 if mode == 'full' else 12
        return candidates[:, :n], torch.full((n,), 1/n)
    coins = draws(len(candidates), 2, seed+2000, (4,))
    if mode == 'match':
        pairs, rest = greedy(hist(candidates, vocab))
        keep = pairs.gather(2, coins.unsqueeze(-1)).squeeze(-1)
    else:
        keep = 2*torch.arange(4)+coins
        rest = torch.arange(8, 16).expand(len(candidates), 8)
    selected = torch.cat((keep, rest), 1)
    return candidates[torch.arange(len(candidates))[:, None], selected], torch.tensor(
        [2/16]*4+[1/16]*8)


def pair_error(g, pairs):
    return (g[pairs[:, 0]]-g[pairs[:, 1]]).square().sum().item()/256


def audit(model, windows, vocab, seed, lang, writer):
    ids = draws(12, len(windows), seed+3000, (16,))
    batches = windows[ids]
    matching, _ = greedy(hist(batches, vocab))
    random_pairs = torch.arange(8).view(4, 2)
    for i, batch in enumerate(batches):
        grads = []
        for x in batch:
            gradient(model, x.unsqueeze(0))
            grads.append(torch.cat([p.grad.flatten() for p in model.parameters()
                                    if p.grad is not None]))
        g = torch.stack(grads).double()
        oracle, _ = greedy(g.unsqueeze(0))
        duplicate = torch.cat((torch.arange(12), torch.arange(4)))
        positive, _ = greedy(hist(batch[duplicate].unsqueeze(0), vocab))
        writer.writerow([lang, seed, i, (g-g.mean(0)).square().sum().item()/720,
                         pair_error(g, random_pairs), pair_error(g, matching[i]),
                         pair_error(g, oracle[0]), pair_error(g[duplicate], positive[0])])


def trial(lang, path, seed, writer):
    vocab, train, _, test = corpus(lang, path)
    windows = train.unfold(0, T+1, 1)
    test = test.unfold(0, T+1, T)
    for mode in random.Random(seed).sample(MODES, len(MODES)):
        torch.manual_seed(seed)
        model = Decoder(vocab)
        opt = torch.optim.AdamW(model.parameters(), lr=.003)
        start = clock()
        ids = draws(600, len(windows), seed+1000, (16,))
        candidates = windows[ids]
        before = clock()
        batches, weights = select(mode, candidates, vocab, seed)
        selection = clock()-before
        update(model, opt, batches, weights)
        elapsed = clock()-start
        model.eval()
        with torch.no_grad():
            nll = sum(len(x)*loss(model, model(x[:, :-1]), x, 0).item()
                      for x in test.split(32))/len(test)
        csv.writer(sys.stdout, lineterminator='\n').writerow(
            [lang, seed, mode, batches.shape[1]*600*T, nll, selection, elapsed])
        sys.stdout.flush()
        if mode == 'full':
            model.train()
            audit(model, windows, vocab, seed, lang, writer)


if __name__ == '__main__':
    torch.set_num_threads(1)
    with open(sys.argv[4], 'w') as f:
        for lang, path in zip(('en', 'fr'), sys.argv[2:4], strict=True):
            trial(lang, path, int(sys.argv[1]), csv.writer(f, lineterminator='\n'))
