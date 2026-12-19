import csv
import hashlib
import random
import sys
from pathlib import Path
from time import perf_counter as clock

import torch
from torch.nn.functional import cross_entropy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm02.run import Decoder, T, corpus as original_corpus, counts, frequencies, prior, contexts, logits

MODES = ('backoff', 'global', 'count', 'adaptive')
GRID = sorted(range(10, 31), key=lambda k: (abs(k-20), k))


BOOKS = {
    'en': '01b38ea4c710a84bc18d0bd41271a5a1a92b94e97b2812f4dece97d4a694725e',
    'fr': 'bd89ef4c406ae063a1eeba2ec0689532e8c83ecfb1fce742cdd22bc47cb888da',
}


def corpus(lang, path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != BOOKS[lang]:
        return original_corpus(lang, path)
    text = raw.decode().replace('\r\n', '\n')
    text = text.split('*** START OF')[1].split('\n', 1)[1].split('*** END OF')[0]
    a, b = len(text)*8//10, len(text)*9//10
    vocab = {c: i for i, c in enumerate(sorted(set(text[:a])))}
    x = torch.tensor([vocab.get(c, len(vocab)) for c in text])
    return len(vocab)+1, x[:a], x[a:b], x[b:]


def groups(n, table):
    size = torch.bucketize(n.sum(1), torch.tensor([10., 100., 1000.]), right=True)
    logq = table.double()
    entropy = -(logq.exp()*logq).sum(1)
    level = torch.bucketize(entropy, torch.tensor([1.5, 2.5]), right=True)
    return size, level


def costs(table, hist):
    # Sum of log losses for each possible context, for each grid point.
    logq, h = table.double(), hist.double()
    return torch.stack([-(h*(logq*(k/20)).log_softmax(1)).sum(1) for k in GRID], 1)


def fit(mode, table, size, level, cost):
    code = {'backoff': 0*size, 'global': 0*size, 'count': size,
            'adaptive': 3*size+level}[mode]
    totals = cost.new_zeros(12, len(GRID)).index_add_(0, code, cost)
    choice = torch.zeros(12, dtype=torch.long) if mode == 'backoff' else totals.argmin(1)
    b = torch.tensor(GRID)[choice[code]]/20
    return table*b[:, None], b, cost[torch.arange(len(code)), choice[code]]


@torch.no_grad()
def evaluate(model, test, table, level):
    model.eval()
    out = torch.cat([logits(model, t, table) for t in test.split(32)])
    ce = cross_entropy(out.transpose(1, 2), test[:, 1:], reduction='none').double()
    codes = level[contexts(test, table.shape[1])]
    stats = []
    for group in range(3):
        part = ce[:, 1:][codes == group]
        stats.extend([part.numel(), part.sum().item()])
    return [ce.mean().item(), ce[:, 0].sum().item(), *stats]


def trial(lang, path, seed, writer, weights):
    v, train, cal, test = corpus(lang, path)
    windows = train.unfold(0, T+1, 1)
    g = torch.Generator().manual_seed(seed+1000)
    batches = windows[torch.randint(len(windows), (400, 16), generator=g)]
    test = test.unfold(0, T+1, T)
    start = clock()
    n = counts(batches, v)
    table = prior('backoff', n, frequencies(n), 0)
    base_time = clock()-start
    start = clock()
    size, level = groups(n, table)
    hist = counts(cal, v)
    cost = costs(table, hist)
    calibration_time = clock()-start
    tables = {}
    for mode in MODES:
        start = clock()
        scaled, b, losses = fit(mode, table, size, level, cost)
        setup = base_time + (0 if mode == 'backoff' else calibration_time + clock()-start)
        tables[mode] = scaled, setup
        for code in range(12):
            mask = 3*size+level == code
            if mask.any():
                weights.writerow([lang, seed, mode, code, round(b[mask][0].item(), 2),
                                  int(hist[mask].sum()), losses[mask].sum().item()])
    for mode in random.Random(seed).sample(MODES, len(MODES)):
        scaled, setup = tables[mode]
        torch.manual_seed(seed)
        model = Decoder(v)
        opt = torch.optim.AdamW(model.parameters(), lr=.003)
        start = clock()
        for batch in batches:
            opt.zero_grad(set_to_none=True)
            out = logits(model, batch, scaled)
            cross_entropy(out.flatten(0, 1), batch[:, 1:].flatten()).backward()
            opt.step()
        elapsed = clock()-start
        writer.writerow([lang, seed, mode, setup, elapsed,
                         *evaluate(model, test, scaled, level)])
        if mode == 'backoff':
            writer.writerow([lang, seed, 'post', '', '',
                             *evaluate(model, test, tables['adaptive'][0], level)])


if __name__ == '__main__':
    torch.set_num_threads(1)
    with open(sys.argv[4], 'w') as f:
        for lang, path in zip(('en', 'fr'), sys.argv[2:4], strict=True):
            trial(lang, path, int(sys.argv[1]), csv.writer(sys.stdout, lineterminator='\n'),
                  csv.writer(f, lineterminator='\n'))
            sys.stdout.flush()
            f.flush()
