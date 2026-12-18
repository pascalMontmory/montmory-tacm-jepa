from itertools import product
from collections import Counter

grid = range(4)
banks = list(product(grid, repeat=6))
pairs = list(product(range(3), range(3, 6)))
scores = [s for s in product((-1, 0, 1), repeat=4)
          if all(abs(a-b) <= 1 for a,b in zip(s,s[1:]))]

def errors(z, f):
    return {i for i,x in enumerate(z) if f[x] != (-1 if i < 3 else 1)}

def edges(z, radius=2):
    return [(i,j) for i,j in pairs if abs(z[i]-z[j]) < radius]

for z in [(0,0,3,2,2,2), (0,0,0,2,2,2), (0,0,0,1,1,1)]:
    print(z, 'strict', len(edges(z)), 'closed', len(edges(z,3)),
          'margin errors', min(len(errors(z,s)) for s in scores),
          'perfect signs possible', set(z[:3]).isdisjoint(z[3:]))

hist = Counter()
count = 0
for z in banks:
    graph = edges(z)
    e = min(len(errors(z,s)) for s in scores)
    best = 6
    for mask in range(64):
        drop = {i for i in range(6) if mask >> i & 1}
        if any(i not in drop and j not in drop for i,j in graph):
            continue
        count += 1
        best = min(best, len(drop))
        cone = tuple(max([-1]+[1-abs(x-z[j]) for j in range(3,6)
                               if j not in drop]) for x in grid)
        assert cone in scores and errors(z,cone) <= drop
    assert e == best and e <= len(graph) <= 3*e
    hist[e,len(graph)] += 1
print('banks',sum(hist.values()),'scores',len(scores),'covers',count)
print('C > E',sum(n for (e,c),n in hist.items() if c>e))
print(sorted(hist.items()))

# Distances squared to avoid rounding at the boundary.
from fractions import Fraction as Q
X, Y = range(4), range(4,8)
states = [(a,t,b) for b in (-1,1) for a,t in product((-1,1), repeat=2)]
for name, code, scale, expected in [
        ('E3r', lambda a,t,b: (a+2*b,), 5, (0,0,0)),
        ('E4', lambda a,t,b: (a,t*b), 1, (4,4,4)),
        ('E4+bit/8', lambda a,t,b: (a,t*b,Q(b,8)), 1, (0,4,4))]:
    points = [code(*state) for state in states]
    d2 = {(i,j): Q(sum((u-v)**2 for u,v in zip(points[i],points[j])), scale)
          for i,j in product(X,Y)}
    graph = [edge for edge,d in d2.items() if d < Q(1,4)]
    cost = min(mask.bit_count() for mask in range(256)
               if all(mask & ((1<<i)|(1<<j)) for i,j in graph))
    result = (sum(d == 0 for d in d2.values()),len(graph),cost)
    print(name, 'collisions, near, margin errors', result)
    assert result == expected
