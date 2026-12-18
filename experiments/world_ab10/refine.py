"""Post-hoc sharpened TV bound and independent polynomial verification."""
from pathlib import Path
from fractions import Fraction as F
import csv
from math import erf,sqrt

root=Path(__file__).parent
n,M=512,2**24
p0=F(1)
for i in range(n):
    p0*=F(M-i,M)
p1=p0*F(n*(n-1),2*(M-n+1))
rest=1-p0-p1
assert rest>0
bound=F(1,20)+F(8,25)*p1+rest
assert bound<F(52506,1000000)
print('0,1,other repeats',float(p0),float(p1),float(rest))
print('passive ceiling',float(bound))


def polynomial(n,a,b):
    v=[1]
    for _ in range(n):
        v=[a*x+b*y for x,y in zip(v+[0],[0]+v)]
    return [F(x,(a+b)**n) for x in v]


with (root/'paired.csv').open() as stream:
    rows=list(csv.DictReader(stream))
assert len(rows)==12
for row in rows:
    m=int(row['pairs'])
    q=polynomial(m,1,1)
    r=polynomial(m,9,41)
    hi,lo=int(row['hi']),int(row['lo'])
    assert sum(q[hi:])<=F(1,20)<sum(q[hi-1:])
    assert sum(r[:lo+1])<=F(1,20)<sum(r[:lo+2])
    pmf=r if row['model']=='useful' else q
    a=sum(pmf[max(hi,lo+1):])
    b=sum(pmf[:min(hi,lo+1)])
    assert [a,b,1-a-b]==[F(row[k]) for k in ('signal','defect','unsure')]
    if m==256 and row['model']=='null':
        print('paired detection',float(b),'gap lower',float(b-bound))
print('12/12 exact tables verified')
# Under P5 the fifth sign comes from a noise coordinate with no further noise.
print('AB-10 P5 oracle theoretical',.5+.4*erf(1/(.35*sqrt(2)))**4)
