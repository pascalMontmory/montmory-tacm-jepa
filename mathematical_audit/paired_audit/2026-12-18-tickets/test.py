from fractions import Fraction as F
from collections import Counter

def check(r,a,b,j):
    n=len(r)
    tickets=list(r)*a+[j]*((b-a)*n)
    counts=Counter(tickets)
    law=[F(counts[i],len(tickets)) for i in r]
    assert law==[F(a+((b-a)*n if i==j else 0),b*n) for i in r]
    assert min(law)>=F(a,b*n)
    return sum(law)

assert check([1],1,2,0)==F(1,2)
print('stale choice, R=[1], j=0, epsilon=1/2, mass=1/2')
# Independent literal ticket counts, unreduced fractions included.
cases=0
for n in range(1,26):
    for j in range(n):
        for b in range(1,9):
            for a in range(b+1):
                assert check(range(n),a,b,j)==1
                cases+=1
print(cases,'valid laws checked')
