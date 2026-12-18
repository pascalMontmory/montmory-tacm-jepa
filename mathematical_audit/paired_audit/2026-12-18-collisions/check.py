from itertools import product
from fractions import Fraction

def audit(x,y):
    # x et y listent respectivement les codes des classes 0 et 1.
    codes = sorted(set(x+y))
    errors = min(sum(d[z] for z in x)+sum(1-d[z] for z in y)
                 for bits in product((0,1), repeat=len(codes))
                 for d in [dict(zip(codes,bits))])
    cross = sum(a == b for a in x for b in y)
    same = sum(a == b for a,b in zip(x,y))
    assert errors <= cross <= 4*errors
    score = Fraction(9,10)-Fraction(4,5)*Fraction(errors,8)
    return errors,cross,same,score

bad = []
for z in product((0,1), repeat=8):
    e,c,s,p = audit(z[:4],z[4:])
    if e and not s:
        bad.append((z,e,c))
print('256 binary encoders; missed by same-background pairs:',len(bad), 'example:', bad[0])
assert bad
for name,f in [('E3r',lambda a,k,b:a+2*b), ('E4',lambda a,k,b:(a,k*b))]:
    result = audit(*(tuple(f(a,k,b) for a,k in product((-1,1),repeat=2))
                     for b in (-1,1)))
    print(name,'E,C,same,accuracy:',*result)
    assert result == ((0,0,0,Fraction(9,10)) if name=='E3r' else (4,4,0,Fraction(1,2)))

from functools import cache
from math import prod

# Reconstituer la banque E4 directement à partir des états.
backgrounds = list(product((-1,1), repeat=2))
bank = frozenset(product(backgrounds, repeat=2))
def healthy(pair):
    (a,k),(u,v) = pair
    return (a,-k) != (u,v)

@cache
def survival(rest,k,eps):
    if not k:
        return Fraction(1)
    favorite = min(rest, key=lambda pair:(not healthy(pair),pair))
    return sum(((eps/len(rest)+(1-eps)*(pair==favorite)) *
                survival(rest-{pair},k-1,eps)
                for pair in rest if healthy(pair)), Fraction(0))

for eps in (Fraction(1,2),Fraction(1)):
    risks = []
    for k in range(14):
        risk = survival(bank,k,eps)
        bound = prod(1-eps*4/(16-t) for t in range(k)) if k<=12 else 0
        assert risk == bound
        print('eps,k,miss:',eps,k,risk)
        risks.append(risk)
    print('first <= 5%:',next(i for i,r in enumerate(risks) if r<=Fraction(1,20)))
    survival.cache_clear()
