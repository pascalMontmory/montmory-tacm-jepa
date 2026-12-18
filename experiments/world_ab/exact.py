"""Independent exhaustive enumeration with integer codes and rational probabilities."""
from collections import defaultdict, Counter
from fractions import Fraction as F
from itertools import product

states=list(product([-1,1],repeat=4))


def code(name,s):
    a,c,b,d=s
    return {'E1':(a,c),'E2':(b,d),'E3':(2*a+b,2*c+d),
            'E3u':(a,b),'E4':(a,c*b),'E3r':(a+2*b,c+2*d)}[name]


def exact(name):
    norm2=5 if name in ('E3','E3r') else 1
    target=defaultdict(Counter)
    labels=defaultdict(Counter)
    marginal=Counter()
    for s in states:
        x=code(name,s)
        marginal[x]+=1
        for t in states:
            p=F(1,16*4)
            for i in [0,1]:
                p*=F(99 if s[i]==t[i] else 1,100)
            target[x][code(name,t)]+=p
        for label in (-1,1):
            labels[x][label]+=F(9 if s[2]==label else 1,160)
    assert sum(map(lambda q: sum(q.values()),target.values()))==1
    loss=F(0)
    for dist in target.values():
        for j in [0,1]:
            mu=sum(y[j]*p for y,p in dist.items())/sum(dist.values())
            loss+=sum(p*(y[j]-mu)**2 for y,p in dist.items())/(2*norm2)
    return loss,sum(max(d.values()) for d in labels.values()),marginal


reference=('E1','E2','E3','E3u','E4','E3r')
for name in reference:
    loss,acc,marg=exact(name)
    print(name,len(marg),loss,float(loss),acc,float(acc))
    assert acc==(F(1,2) if name in ('E1','E4') else F(9,10))
    if name in ('E2','E3u','E4'):
        assert marg==exact('E1')[2]
assert exact('E3')[2]==exact('E3r')[2]
assert exact('E3')[0]-exact('E1')[0]==F(2401,12500)
