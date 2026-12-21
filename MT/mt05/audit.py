"""Audit reachability, observability and a deliberately informative A-only basis."""
from measure import ALPHABET, task, tests, rule, training, fit, predict, np
from pathlib import Path
import csv
import sys


def walk(edges,q,word):
    for c in word:
        q = edges[c][q]
    return q


def audit(rows):
    groups = tests()
    ids = [np.array([[ALPHABET.index(c) for c in w] for w in group]).T for group in groups]
    sets = {d:training(d) for d in (2,3,4)}
    for seed in range(5100,5200):
        edges = task(seed)
        for depth,(words,index) in sets.items():
            basis = [words[i] for i in index[0,0]]
            reached = {walk(edges,0,w) for w in basis}
            observable = {q for q in range(5) if any(walk(edges,q,w)==0 for w in basis)}
            # Each suffix, being a permutation, accepts exactly one start.
            rank = len(reached & observable)
            r = rows[seed,depth]
            assert rank==int(r['rank'])
            assert (rank==5)==(int(r['pair_hits'])+int(r['long_hits'])==1536)
        small = ['A'*i for i in range(5)]
        observed = {p+b+s:rule(edges,p+b+s) for p in small for s in small
                    for b in ['',*ALPHABET]}
        assert len(observed)==85 and set(observed).issubset(words)
        blocks = np.array([[[observed[p+b+s] for s in small] for p in small]
                           for b in ['',*ALPHABET]],dtype=float)
        reconstructed = {}
        for letter,block in zip(ALPHABET,blocks[1:]):
            assert np.all(block.sum(axis=1)==1)
            reconstructed[letter] = tuple((-block.argmax(axis=1))%5)
        assert reconstructed==edges
        h,a,w = fit(blocks)
        states = [h]
        for _ in range(4):
            states.append(states[-1] @ a[0])
        states = np.array(states)
        np.testing.assert_allclose(states @ w,[1,0,0,0,0],atol=1e-12,rtol=0)
        for symbol,op in zip(ALPHABET,a):
            np.testing.assert_allclose(states @ op,states[list(edges[symbol])],atol=1e-12,rtol=0)
        for group,x in zip(groups,ids):
            expected = [walk(edges,0,s) for s in group]
            expected_direct = [walk(reconstructed,0,s) for s in group]
            assert expected_direct==expected
            assert np.array_equal(predict((h,a,w),x), np.array(expected)==0)
    print('100 tasks, 85 observations, exact transitions and all predictions verified')


if __name__ == '__main__':
    with Path(sys.argv[1]).open() as f:
        audit({(int(r['seed']),int(r['depth'])):r for r in csv.DictReader(f)
               if r['method']=='spectral'})
