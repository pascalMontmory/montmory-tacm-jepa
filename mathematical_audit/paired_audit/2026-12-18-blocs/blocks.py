"""Contrôles exacts fixés avant exécution. Unité de distance = 1/4."""
from fractions import Fraction as F
from itertools import permutations, product
from math import comb, prod

def defects(g):
    # x = g(fond)*commande, dans les deux sens depuis 0
    return sum(a*(a*v) < 4 for a in (-1,1) for v in g), abs(g[0]-g[1]) > 1

bank = [(4,4),(4,5),(5,4),(4,6),(-4,-4),(4,3)]
print('cell failures, background violation', list(map(defects,bank)))
assert [any(defects(g)) for g in bank] == [False]*3+[True]*3
# Deux blocs, quatre cellules en échec dans un seul. Même un plafond à N échoue.
print('mutation',sum(defects(g)[0] for g in [bank[0],bank[4]]),
      'failed cells, 1 bad block, uniform miss 1/2 vs clipped B=2 bound 0')

def bound(n,b,k,e):
    return 0 if k+b>n else prod(1-F(b,n-t)*e for t in range(k))

def walk(h,r,w,e):
    global nodes
    nodes += 1
    mass[len(h)] += w
    if not r:
        return
    # Choix libre sensible à l'ordre, uniquement sur identifiants.
    j = sum((t+1)*(i+1) for t,i in enumerate(h)) % len(r)
    tickets = list(r)*e.numerator + [r[j]]*((e.denominator-e.numerator)*len(r))
    law = {i:F(tickets.count(i),len(tickets)) for i in r}
    assert sum(law.values()) == 1 and min(law.values()) >= e/len(r)
    for i,p in law.items():
        if not any(defects(layout[i])):
            walk(h+(i,),tuple(x for x in r if x!=i),w*p,e)

nodes = checks = 0
for layout in permutations(bank):
    for e in map(F,['0','1/4','1/2','1']):
        mass = [F(0)]*7
        walk((),tuple(range(6)),F(1),e)
        for k,b in product(range(7),range(4)):
            assert 0 <= mass[k] <= bound(6,b,k,e)
            if e==1:
                assert mass[k] == F(comb(3,k),comb(6,k))
            checks += 1
print(nodes,'nodes including zero weights,', checks,'bounds, no mismatch')
