"""Recompute all query sets from saved transition tables without NumPy."""
import csv
import sys
from collections import defaultdict
from functools import lru_cache

AXES = ('start','word','end')
KINDS = ('empty','single','multiple')
GOLD = {'mod5':'0123401234','merge':'0123401102'}


@lru_cache(None)
def answers(code):
    assert len(code) == 10 and set(code) <= set('01234')
    edges = list(map(int,code))
    sets = [[set() for _ in range(n)] for n in (1280,25,1280)]
    for start in range(5):
        for word in range(256):
            end = start
            for shift in reversed(range(8)):
                end = edges[2*end+((word>>shift)&1)]
            sets[0][5*word+end].add(start)
            sets[1][5*start+end].add(word)
            sets[2][256*start+word].add(end)
    return sets


@lru_cache(None)
def audit(task,code):
    scores = {}
    for axis, ref, pred in zip(AXES, answers(GOLD[task]), answers(code)):
        for i,kind in enumerate(KINDS):
            hits = [a==b for a,b in zip(ref,pred) if min(len(a),2)==i]
            scores[axis,kind] = (sum(hits),len(hits))
    return scores


def main(path, seeds, sizes):
    groups = defaultdict(list)
    with open(path) as f:
        for r in csv.DictReader(f):
            groups[r['task'],int(r['n']),r['method'],int(r['seed'])].append(r)
    assert len(groups) == 4*len(seeds)*len(sizes)
    print('task n method start% word% end% perfect')
    for task in GOLD:
        print(task, audit(task,GOLD[task]))
        for n in sizes:
            perfect = {}
            for method in ('spectral','direct'):
                perfect[method] = set()
                sums = [0,0,0]
                by_kind = defaultdict(list)
                for seed in seeds:
                    rows = groups[task,n,method,seed]
                    assert len(rows)==9 and len({r['transitions'] for r in rows})==1
                    counts = {(r['axis'],r['cardinality']):(int(r['hits']),int(r['total'])) for r in rows}
                    assert counts == audit(task,rows[0]['transitions'])
                    hits = [sum(counts[a,k][0] for k in KINDS) for a in AXES]
                    for kind in KINDS:
                        by_kind[kind].append(counts["start",kind])
                    full = [x==y for x,y in zip(hits,(1280,25,1280))]
                    assert len(set(full)) == 1
                    if all(full):
                        perfect[method].add(seed)
                    if n==255:
                        assert all(full)
                    sums = [x+y for x,y in zip(sums,hits)]
                print(task,n,method,*[round(100*x/(len(seeds)*y),2) for x,y in zip(sums,(1280,25,1280))],len(perfect[method]))
                if task == 'merge':
                    print('start by cardinality', {k:round(100*sum(h for h,t in pairs)/sum(t for h,t in pairs),2)
                                                   for k,pairs in by_kind.items()})
            a,b = perfect.values()
            print('spectral wins/losses',len(a-b),len(b-a))


if __name__ == '__main__':
    main(sys.argv[1], range(4000,4020), (26,64,128,255))
    main(sys.argv[2], range(4100,4200), (64,128))
