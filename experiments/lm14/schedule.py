import csv
import json
import math
import sys
from itertools import combinations,product
from pathlib import Path

BOOKS = ['1342','1661','13951','13846']


def select(folder):
    with open(folder/'map.csv') as f:
        rows = list(csv.DictReader(f))
    data = {}
    for r in rows:
        a,b = float(r['energy']),float(r['error'])
        assert 0<a<math.inf and 0<=b<math.inf
        data[r['book'],int(r['layer']),int(r['head'])] = a,b
    assert len(data)==len(rows) and set(data)==set(product(BOOKS,range(30),range(9)))
    plan = {}
    for i in range(30):
        eligible = [h for h in range(9) if all(data[b,i,h][1]<=.05**2*data[b,i,h][0] for b in BOOKS)]
        def cost(heads):
            return max(sum(data[b,i,h][1] for h in heads)/sum(data[b,i,h][0] for h in range(9))
                       for b in BOOKS)
        for n in range(len(eligible),-1,-1):
            best = min(combinations(eligible,n),key=cost)
            if cost(best)<=.01**2:
                plan[str(i)] = list(best)
                break
    return plan,data


if __name__=='__main__':
    folder = Path(sys.argv[1])
    plan,_ = select(folder)
    with open(folder/'plan.json','x') as f:
        json.dump(plan,f)
        f.write('\n')
    print(plan)
