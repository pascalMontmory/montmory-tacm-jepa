import csv
import hashlib
import random
import sys
import time
from pathlib import Path

import torch
from torch import nn
from torch.nn.functional import cross_entropy

T = 64
MODES = ['next', 'dense', 'iid', 'sticky', 'switch']


class Decoder(nn.Module):
    def __init__(self, vocab):
        super().__init__()
        self.token = nn.Embedding(vocab, 48)
        self.pos = nn.Parameter(torch.randn(T, 48) * 0.02)
        self.block = nn.TransformerEncoderLayer(
            48, 4, 96, dropout=0., activation='gelu', batch_first=True, norm_first=True)
        self.norm = nn.LayerNorm(48)
        self.head = nn.ModuleList(nn.Linear(48, vocab) for _ in range(3))
        self.register_buffer('mask', torch.ones(T, T, dtype=torch.bool).triu(1))

    def forward(self, x):
        return self.norm(self.block(self.token(x) + self.pos, src_mask=self.mask))


def loss(model, h, batch, index):
    offset = 2 ** index
    logits = model.head[index](h[:, :T+1-offset])
    return cross_entropy(logits.flatten(0, 1), batch[:, offset:].reshape(-1))


def choose(mode, last, u):
    if mode == 'next':
        return []
    if mode == 'dense':
        return [(1, .5), (2, .5)]
    repeat = dict(iid=20, sticky=27, switch=13)[mode]
    p = 20 if last is None else (repeat if last == 1 else 40-repeat)
    return [(1, 20/p)] if u < p else [(2, 20/(40-p))]


def train(seed, mode, vocab, batches, test):
    torch.manual_seed(seed)
    model = Decoder(vocab)
    opt = torch.optim.AdamW(model.parameters(), lr=.003)
    rng = random.Random(seed + 5000)
    last = None
    count = 0
    start = time.perf_counter()
    for batch in batches:
        opt.zero_grad(set_to_none=True)
        h = model(batch[:, :-1])
        objective = loss(model, h, batch, 0)
        for last, weight in choose(mode, last, rng.randrange(40)):
            count += int(last == 1)
            objective = objective + .3 * weight * loss(model, h, batch, last)
        objective.backward()
        opt.step()
    seconds = time.perf_counter() - start
    model.eval()
    with torch.no_grad():
        scores = [loss(model, model(b[:, :-1]), b, 0).item()
                  for b in test.split(32)]
    return [seed, mode, sum(scores)/len(scores), seconds, count]


def main(path, seed):
    data = Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == '86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed'
    alphabet = sorted(set(data))
    ids = torch.tensor([alphabet.index(c) for c in data])
    cut = len(ids)*9//10
    windows = ids[:cut].unfold(0, T+1, 1)
    batches = windows[torch.randint(len(windows), (400, 16),
                                    generator=torch.Generator().manual_seed(seed+1000))]
    test = ids[cut:].unfold(0, T+1, T)
    test = test[:len(test)//32*32]
    order = MODES.copy()
    random.Random(seed+9000).shuffle(order)
    for mode in order:
        csv.writer(sys.stdout, lineterminator='\n').writerow(
            train(seed, mode, len(alphabet), batches, test))
        sys.stdout.flush()


if __name__ == '__main__':
    torch.set_num_threads(1)
    main(sys.argv[1], int(sys.argv[2]))
