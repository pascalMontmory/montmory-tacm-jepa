import csv
import hashlib
import math
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter as clock

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm07.run import GRID, load

PREFIX = 32768
N = 4096
BOOKS = ('1342', '1661', '13951', '13846')
HASH = {line.split()[1][:-4]: line.split()[0] for line in
        Path(__file__).with_name('books.sha256').read_text().splitlines()}


class Memory:
    def __init__(self, prefix, vocab):
        self.vocab = vocab
        self.n = 0
        self.counts = [Counter() for _ in range(3)]
        self.totals = [Counter(), Counter()]
        history = ()
        for y in prefix:
            self.observe(history, y)
            history = (*history, y)[-2:]

    def observe(self, h, y):
        self.n += 1
        self.counts[0][y] += 1
        for k in range(1, len(h)+1):
            self.totals[k-1][h[-k:]] += 1
            self.counts[k][(*h[-k:], y)] += 1

    def prob(self, h, y):
        p = (self.counts[0][y]+1/self.vocab)/(self.n+1)
        for k in range(1, len(h)+1):
            p = (self.counts[k][(*h[-k:],y)]+10*p)/(self.totals[k-1][h[-k:]]+10)
        return p

    def entries(self):
        return sum(map(len, self.counts+self.totals))


class Policy:
    def __init__(self):
        self.logmass = [-math.log(len(GRID))]*len(GRID)

    def predict(self):
        return sum(math.exp(x)*b for x,b in zip(self.logmass, GRID))

    def observe(self, p, q):
        scores = [x+math.log((1-b)*p+b*q) for x,b in zip(self.logmass, GRID)]
        high = max(scores)
        z = high+math.log(sum(math.exp(x-high) for x in scores))
        self.logmass = [x-z for x in scores]


def read_ids(path, book, tok):
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == HASH[book]
    text = raw.decode().replace('\r\n', '\n')
    text = text.split('*** START OF')[1].split('\n',1)[1].split('*** END OF')[0]
    ids = tok.encode(text, add_special_tokens=False, verbose=False)
    start = len(ids)//2
    assert start+PREFIX+N <= len(ids)
    return start, ids[start:start+PREFIX+N]


def neural(model, seq, span):
    probs = []
    for i in range(PREFIX, PREFIX+N, span):
        x = torch.tensor([seq[i-1:i+span-1]])
        hidden = model.model(x, use_cache=False).last_hidden_state[0]
        for j in range(0, span, 256):
            scores = model.lm_head(hidden[j:j+256])
            y = torch.tensor(seq[i+j:i+j+256])
            logp = scores.log_softmax(1)[torch.arange(256), y]
            probs.extend(logp.double().exp().tolist())
    return probs


def stream(seq, vocab, online, predictions):
    start = clock()
    mem = Memory(seq[:PREFIX], vocab)
    initial = mem.entries()
    setup = clock()-start
    policies = [Policy() for _ in predictions]
    rows = []
    start = clock()
    for i in range(N):
        h = tuple(seq[PREFIX+i-2:PREFIX+i])
        b = [policy.predict() for policy in policies]
        y = seq[PREFIX+i]
        q = mem.prob(h, y)
        for p, policy in zip(predictions, policies):
            policy.observe(p[i], q)
        if online:
            mem.observe(h, y)
        rows.append((q, *b))
    return rows, (initial, mem.entries(), setup, clock()-start)


@torch.inference_mode()
def run(folder, root, out):
    torch.set_num_threads(4)
    model, tok = load(folder)
    out.mkdir()
    with (out/'scores.csv').open('w') as scores, (out/'costs.csv').open('w') as costs:
        writer = csv.writer(scores, lineterminator='\n')
        info = csv.writer(costs, lineterminator='\n')
        writer.writerow(['book','i','p256','p2048','fixed','f256','f2048','online','o256','o2048'])
        info.writerow(['book','start','neural256','neural2048','memory','initial','final','setup','stream'])
        for book in BOOKS:
            offset, seq = read_ids(root/(book+'.txt'), book, tok)
            probs, times = [], []
            for span in (256, 2048):
                start = clock()
                probs.append(neural(model, seq, span))
                times.append(clock()-start)
                print(book, span, times[-1], flush=True)
            traces = []
            for online in (False, True):
                rows, timings = stream(seq, len(tok), online, probs)
                traces.append(rows)
                info.writerow([book, offset, *times, 'online' if online else 'fixed', *timings])
            for i, (p, r, fixed, online) in enumerate(zip(*probs, *traces, strict=True)):
                writer.writerow([book, i, p, r, *fixed, *online])
            scores.flush()
            costs.flush()


if __name__ == '__main__':
    run(*map(Path,sys.argv[1:]))
