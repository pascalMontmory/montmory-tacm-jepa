"""Audit the recorded memory scores and evaluate the history controls."""
import csv
import math
import sys
from pathlib import Path

from run import BOOKS, PREFIX, N, Memory, Policy, read_ids


def evict(mem, first):
    mem.n -= 1
    for k in range(3):
        key = first[0] if k == 0 else first[:k+1]
        tables = [(mem.counts[k], key)]
        if k:
            tables.append((mem.totals[k-1], first[:k]))
        for counts, key in tables:
            assert counts[key] > 0
            counts[key] -= 1
            if not counts[key]:
                del counts[key]


def controls(seq, vocab, scores):
    rolling = Memory(seq[:PREFIX], vocab)
    policy = Policy()
    # Cross-check the original two memory implementations by rebuilding
    # their tables at regular boundaries in the replay.
    for i, row in enumerate(scores):
        t = i+PREFIX
        if i%512 == 0:
            fresh = Memory(seq[i:t], vocab)
            assert fresh.counts == rolling.counts and fresh.totals == rolling.totals
            full = Memory(seq[:t], vocab)
            fixed = Memory(seq[:PREFIX], vocab)
        if i%2048 == 0:
            local, restart = Memory(seq[t-1:t], vocab), Policy()
        h, y = tuple(seq[t-2:t]), seq[t]
        local_h = h if i%2048 else h[-1:]
        p = float(row['p2048'])
        assert math.isclose(full.prob(h,y), float(row['online']), rel_tol=1e-12)
        assert math.isclose(fixed.prob(h,y), float(row['fixed']), rel_tol=1e-12)
        w, b = policy.predict(), restart.predict()
        q, r = rolling.prob(h,y), local.prob(local_h,y)
        policy.observe(p,q)
        restart.observe(p,r)
        evict(rolling,tuple(seq[i:i+3]))
        rolling.observe(h,y)
        local.observe(local_h,y)
        full.observe(h,y)
        assert rolling.n == PREFIX and local.n == 2+i%2048
        yield [row['book'],i,q,w,r,b]


if __name__ == '__main__':
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(sys.argv[1], local_files_only=True)
    root, folder = map(Path,sys.argv[2:])
    with open(folder/'scores.csv') as source:
        data = list(csv.DictReader(source))
    with open(folder/'controls.csv','x') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['book','i','rolling','rolling_weight','local','local_weight'])
        for book in BOOKS:
            _, seq = read_ids(root/(book+'.txt'),book,tok)
            scores = [r for r in data if r['book']==book]
            assert len(scores)==N
            writer.writerows(controls(seq, len(tok), scores))
