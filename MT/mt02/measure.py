"""MT-02: fit one transition table, then query its eight-bit relation."""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'mt01'))
from run import POOL, INDEX, complete, extract
from discrete import project
import numpy as np

TABLE = ((0,1), (2,3), (4,0), (1,1), (0,2))
SIZES = (26,64,128,255)
SEEDS = range(4000,4020)
AXES = ('start','word','end')


def truth(task, start, word):
    if task == 'mod5':
        return (start * 2**len(word) + int(word or '0', 2)) % 5
    assert task == 'merge'
    for b in word:
        start = TABLE[start][int(b)]
    return start


def spectral(observed):
    known = np.zeros(len(POOL), dtype=bool)
    values = np.full((len(POOL),5), .2)
    for word, cls in observed.items():
        known[INDEX[word]] = True
        values[INDEX[word]] = np.eye(5)[cls]
    _, edges, _ = project(extract(complete(values, known)))
    return edges.argmax(axis=2).T


def direct(observed):
    counts = np.zeros((5,2,5), dtype=int)
    for word, arrival in observed.items():
        if word and word[:-1] in observed:
            counts[observed[word[:-1]],int(word[-1]),arrival] += 1
    assert np.all((counts > 0).sum(axis=2) <= 1)
    return np.where(counts.sum(axis=2) > 0, counts.argmax(axis=2),
                    counts.sum(axis=0).argmax(axis=1))


def relation(edges):
    # Expand prefixes in lexical order. Output axes are start, word, end.
    states = np.arange(5)[:,None]
    for _ in range(8):
        states = edges[states].reshape(5,-1)
    return np.eye(5,dtype=bool)[states]


def counts(pred, target):
    for axis in range(3):
        size = target.sum(axis=axis)
        correct = (pred == target).all(axis=axis)
        for mask in (size == 0, size == 1, size > 1):
            yield int(correct[mask].sum()), int(mask.sum())


def measure(out, seeds=SEEDS, sizes=SIZES):
    result = csv.writer(out, lineterminator='\n')
    result.writerow(['task','seed','n','method','transitions','axis','cardinality','hits','total'])
    for task in ('mod5','merge'):
        target = np.eye(5,dtype=bool)[[[truth(task,s,f'{w:08b}') for w in range(256)]
                                      for s in range(5)]]
        for seed in seeds:
            order = POOL.copy()
            random.Random(seed).shuffle(order)
            for n in sizes:
                observed = {w:truth(task,0,w) for w in order[:n]}
                for method in (spectral,direct):
                    edges = method(observed)
                    pred = relation(edges)
                    code = ''.join(map(str,edges.ravel()))
                    if n == 255:
                        assert np.array_equal(pred,target)
                    for i,(hits,total) in enumerate(counts(pred,target)):
                        result.writerow([task,seed,n,method.__name__,code,AXES[i//3],
                                         ('empty','single','multiple')[i%3],hits,total])


if __name__ == '__main__':
    with Path(sys.argv[1]).open('x') as out:
        if sys.argv[2:] == ["--holdout"]:
            measure(out, range(4100,4200), (64,128))
        else:
            measure(out)
