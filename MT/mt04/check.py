"""Recompute continual learning metrics from the per-phase counts."""
import csv
from collections import defaultdict
from statistics import mean
import sys


def report(path,width):
    tasks = ('ones2','ones3','ones4','ones5','ones6','binary3','binary5')
    methods = ('stream','batch','cap6','latest')
    records = {}
    with open(path) as f:
        for i,p,m,t,*values in list(csv.reader(f))[1:]:
            key = int(i),int(p),m,t
            assert key not in records
            records[key] = tuple(map(int,values))
    print(path, 'initial%, final%, max drop (pp), final rank, bytes, disagreements')
    for method in methods:
        first, final, drops = [],[],[]
        diffs = 0
        ranks = set()
        for order in range(14):
            seq = tasks if order<7 else tasks[::-1]
            seq = seq[order%7:]+seq[:order%7]
            history = defaultdict(list)
            for phase in range(1,8):
                for task in seq[:phase]:
                    rank,size,h,j,a,b = records.pop((order,phase,method,task))
                    assert all(0<=x<=1024 for x in (h,j,a,b))
                    assert size == 8*width*(3*63*phase if method=='batch' else 3*width+phase)
                    assert 1<=rank<=width
                    if method=='batch':
                        assert a==b==0
                    if method=='cap6':
                        assert rank<=6
                    diffs += a+b
                    past = history[task]
                    if past:
                        drops.append(max(0,max(past)-h-j))
                    else:
                        first.append(h+j)
                    past.append(h+j)
                    if phase==7:
                        ranks.add(rank)
                        final.append(h+j)
            if method=='stream' and width==69:
                assert all(x==2048 for scores in history.values() for x in scores)
        print(method, *(round(x*100/2048,3) for x in (mean(first),mean(final),max(drops))),
              sorted(ranks),size,diffs)
    assert not records


if __name__ == '__main__':
    report(sys.argv[1],69)
    report(sys.argv[2],63)
