from itertools import product, combinations
from collections import Counter

# All lengths in half-units. Left vertices 0,1 and right vertices 2,3.
edges = tuple(product(range(2), range(2, 4)))

def graph(x, slack):
    return frozenset((i,j) for i,j in edges if abs(x[i]-x[j])+slack < 4)

def packing(g):
    return max(n for n in range(3) for pairs in combinations(g,n)
               if len({v for pair in pairs for v in pair}) == 2*n)

def cover(g):
    return min(sum(bits) for bits in product(range(2), repeat=4)
               if all(bits[i] or bits[j] for i,j in g))

counts = Counter()
gaps = Counter()
total = 0
for w in product(range(5), repeat=4):
    cert = graph(w,2)
    b = packing(cert)
    worst = 4
    for noise in product((-1,0,1), repeat=4):
        z = tuple(a+e for a,e in zip(w,noise))
        real = graph(z,0)
        cost = cover(real)
        assert cert <= real and b <= cost
        worst = min(worst,cost)
        counts[b,cost] += 1
        total += 1
    gaps[b,worst] += 1
    if b < worst:
        print("gap in half-units",w)
assert total == 50625
print(total, sorted(counts.items()))
print("certified vs minimum over perturbations",sorted(gaps.items()))
