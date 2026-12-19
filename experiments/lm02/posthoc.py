"""Exploratory control after the initial runs. No change to training."""
import csv
import sys
import torch
from run import Decoder, T, corpus, counts, frequencies, prior, logits, cross_entropy


@torch.no_grad()
def probs(model, seq, table):
    x = seq.unfold(0, T+1, T)
    scores = torch.cat([logits(model, b, None) for b in x.split(32)])
    neural = scores.softmax(-1).flatten(0, 1)
    target = x[:, 1:].reshape(-1, 1)
    from run import contexts
    tab = torch.zeros_like(scores)
    tab[:, 1:] = table[contexts(x, table.shape[1])]
    freq = tab.softmax(-1).flatten(0, 1)
    diff = freq - neural
    c = (diff.gather(1, target).sum() - (neural*diff).sum()).item()
    v = diff.square().sum().item()
    return neural.gather(1, target), freq.gather(1, target), c/v if v else 0.


def mix(a, b, w):
    return -((1-w)*a+w*b).log().mean().item()


def trial(lang, path, seed):
    v, train, cal, test = corpus(lang, path)
    windows = train.unfold(0, T+1, 1)
    g = torch.Generator().manual_seed(seed+1000)
    batches = windows[torch.randint(len(windows), (400, 16), generator=g)]
    n = counts(batches, v)
    table = prior('backoff', n, frequencies(n), 0)
    torch.manual_seed(seed)
    model = Decoder(v)
    opt = torch.optim.AdamW(model.parameters(), lr=.003)
    for batch in batches:
        opt.zero_grad(set_to_none=True)
        out = logits(model, batch, None)
        cross_entropy(out.flatten(0, 1), batch[:, 1:].flatten()).backward()
        opt.step()
    model.eval()
    a, b, raw = probs(model, cal, table)
    w = min(1., max(0., raw))
    grid = min([i/100 for i in range(101)], key=lambda t: mix(a, b, t))
    a, b, _ = probs(model, test, table)
    csv.writer(sys.stdout, lineterminator='\n').writerow(
        [lang, seed, w, grid, *[mix(a, b, t) for t in (0, 1, .5, w, grid)]])


if __name__ == '__main__':
    torch.set_num_threads(1)
    for lang, path in zip(('en', 'fr'), sys.argv[2:], strict=True):
        trial(lang, path, int(sys.argv[1]))
