"""Exact noiseless mixed moment tensor norms, including 10% label flips."""
from itertools import product
from fractions import Fraction as F
from math import prod, factorial

for p in range(1,5):
    signs=list(product([-1,1],repeat=4))
    norms=[]
    for degree in range(1,5):
        val=0
        for indices in product(range(4),repeat=degree):
            moment=sum(prod(x[:p])*prod(x[i] for i in indices) for x in signs)*F(4,5*16)
            val+=moment**2
        if degree<p: assert val==0
        if degree==p: assert val==factorial(p)*F(16,25)
        norms.append(str(val))
    print(p,*norms)
