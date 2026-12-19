"""Exploratory replay of full only. Save pairwise gradient distances."""
import csv
import itertools
import sys
import torch
from run import Decoder, T, corpus, draws, gradient, update

EDGES = list(itertools.combinations(range(16), 2))


def replay(lang, path, seed, writer):
    vocab, train, _, _ = corpus(lang, path)
    windows = train.unfold(0, T+1, 1)
    torch.manual_seed(seed)
    model = Decoder(vocab)
    opt = torch.optim.AdamW(model.parameters(), lr=.003)
    ids = draws(600, len(windows), seed+1000, (16,))
    update(model, opt, windows[ids], torch.full((16,), 1/16))
    audit = draws(12, len(windows), seed+3000, (16,))
    for i, batch in enumerate(windows[audit]):
        grads = []
        for x in batch:
            gradient(model, x.unsqueeze(0))
            grads.append(torch.cat([p.grad.flatten() for p in model.parameters()
                                    if p.grad is not None]))
        g = torch.stack(grads).double()
        writer.writerow([lang, seed, i, *[(g[u]-g[v]).square().sum().item() for u,v in EDGES]])


if __name__ == '__main__':
    torch.set_num_threads(1)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    for lang, path in zip(('en', 'fr'), sys.argv[2:], strict=True):
        replay(lang, path, int(sys.argv[1]), writer)
