"""Exploratory projection into a deterministic five-state model."""
from run import POOL, SIZES, SEEDS, complete, extract, tests, evaluate
import random
import csv
import sys
import numpy as np


def project(model):
    h,a,w = model
    assert w.shape == (5,5)
    transition = np.linalg.solve(w, a @ w)
    initial = int(np.argmax(h @ w))
    edges = transition.argmax(axis=2)
    return np.eye(5)[initial], np.eye(5)[edges], np.eye(5)


def audit(seeds=SEEDS, sizes=SIZES):
    groups = tests()
    for seed in seeds:
        order = list(range(255))
        random.Random(seed).shuffle(order)
        for n in sizes:
            known = np.zeros(255,dtype=bool)
            known[order[:n]] = True
            values = np.full((255,5), .2)
            values[known] = np.eye(5)[groups[0][1][known]]
            model = project(extract(complete(values,known)))
            initial,trans,_ = model
            correct = sum(trans[b,r].argmax() == (2*r+b)%5 for b in range(2) for r in range(5))
            exact = int(initial.argmax() == 0 and correct == 10)
            hits = [int((evaluate(model,bits)==labels).sum()) for bits,labels in groups[1:]]
            if exact:
                assert hits == [256,1024,1024,1024]
            yield [seed,n,int(initial.argmax()),correct,exact,*hits]


if __name__ == '__main__':
    with open(sys.argv[1],'x') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow('seed n initial edges exact hits8 hits16 hits32 hits64'.split())
        writer.writerows(audit(range(3000,3100), (64,)) if sys.argv[2:] == ["--holdout"] else audit())
