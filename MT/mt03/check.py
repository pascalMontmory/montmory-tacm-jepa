"""Audit the clean ranks using disjoint row supports, without floating point."""
import csv
import itertools
from statistics import median
import sys


def exact_rank(task, k, depth):
    words = [w for n in range(depth+1) for w in itertools.product((0,1), repeat=n)]
    def accept(bits):
        state = 0
        for bit in bits:
            state = ((2 if task=='binary' else 1)*state + bit) % k
        return state == 0
    supports = {frozenset(s for s in words if accept(p+s)) for p in words}
    supports.discard(frozenset())
    assert all(a.isdisjoint(b) for a,b in itertools.combinations(supports,2))
    return len(supports)


def check(paths):
    data = {}
    for path in paths:
        with open(path) as f:
            for task,k,d,n,method,seed,r,h,j in list(csv.reader(f))[1:]:
                key = (task,int(k),int(d),method,int(seed))
                assert key not in data and int(n) == 2**(2*int(d)+2)-1
                assert 0<=int(h)<=4096 and 0<=int(j)<=1024
                data[key] = (int(r),int(h),int(j))
    for task, periods in [('ones',range(2,7)),('binary',(3,5))]:
        for k in periods:
            ranks = []
            for d in range(1,6):
                auto = data.pop((task,k,d,'auto',-1))
                cap = data.pop((task,k,d,'cap2',-1))
                assert auto[0] == exact_rank(task,k,d)
                assert cap[0] == min(2,auto[0])
                ranks.append(auto[0])
            assert auto == (k,4096,1024)
            print(task,k,ranks,'cap2',cap)
            for m in ['noise','noise41']:
                trials = [data.pop((task,k,5,m,i)) for i in range(4400,4420)]
                print(m,median(r for r,_,_ in trials),trials.count((k,4096,1024)),
                      sum((h,j)==(4096,1024) for _,h,j in trials))
    assert not data


if __name__ == '__main__':
    check(sys.argv[1:])
