"""AB-15. All probability masses are integer multiples of 10**(-n)."""
from collections import Counter
from itertools import product, combinations, accumulate
from fractions import Fraction
from pathlib import Path
import csv


def walk(n, lo, hi, p, look):
    k, a, b = look
    live = Counter({0:1})
    out = Counter()
    for i in range(1,n+1):
        next_live = Counter()
        for c, mass in live.items():
            for z, weight in [(c,10-p),(c+1,p)]:
                s = max(z,i-z) if lo else z
                if lo <= z and z+n-i <= hi:
                    defect = True
                elif z > hi or z+n-i < lo:
                    defect = False
                elif i == k and (s <= a or s >= b):
                    defect = s <= a
                else:
                    next_live[z] += mass*weight
                    continue
                out[i,defect] += mass*weight*10**(n-i)
        live = next_live
    assert not live and sum(out.values())==10**n
    return out


def exhaustive(n, lo, hi, ps, look):
    # Every full string, including the unobserved suffix. Determine possible
    # verdicts by enumerating the attainable final counts at each prefix.
    k,a,b=look
    out={p:Counter() for p in ps}
    possible={(i,c):{lo<=x<=hi for x in range(c,c+n-i+1)}
              for i in range(1,n+1) for c in range(i+1)}
    for bits in product(range(2),repeat=n):
        m=sum(bits)
        for i,c in enumerate(accumulate(bits),1):
            options=possible[i,c]
            if len(options)==1:
                result=next(iter(options))
                assert result==(lo<=m<=hi)
                break
            if i==k:
                s=max(i-c,c) if lo else c
                if s<=a or s>=b:
                    result=s<=a
                    break
        for p in ps:
            out[p][i,result]+=p**m*(10-p)**(n-m)
    return out


def stats(out,p):
    error=sum(w for (_,v),w in out.items() if v!=(p==5))
    cost=sum(i*w for (i,_),w in out.items())
    return error,cost


def save(name,header,rows):
    with Path(__file__).with_name(name+'.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)


summary, raw, search = [], [], []
for n,l,h,ps in [(13,0,9,[9,5]),(17,5,12,[9,1,5])]:
    unit=10**n
    feasible=[]
    for k in range(1,n):
        for a,b in combinations(range(-1,k+2),2):
            look=k,a,b
            errors,costs=zip(*(stats(walk(n,l,h,p,look),p) for p in ps))
            valid=max(errors)*20<=unit
            search.append([n,k,a,b,valid,max(errors),max(costs),sum(costs)])
            if valid:
                feasible.append((max(costs),sum(costs),look))
    best=min(feasible)[2]
    base=(0,-1,1)
    for name,look in [('certain',base),('extra',best)]:
        check=exhaustive(n,l,h,ps,look)
        for p in ps:
            d=walk(n,l,h,p,look)
            assert d==check[p]
            e,c=stats(d,p)
            assert 20*e<=unit
            q95=next(i for i in range(1,n+1)
                     if 20*sum(w for (j,_),w in d.items() if j<=i)>=19*unit)
            summary.append([n,name,*look,p,Fraction(e,unit),Fraction(c,unit),q95,max(i for i,_ in d)])
            print(n,name,look,p,e/unit,c/unit,q95,summary[-1][-1])
            for (i,v),w in sorted(d.items()):
                raw.append([n,name,p,i,int(v),w])
save('summary','n method k a b p10 error mean q95 maximum',summary)
save('stops','n method p10 time defect mass_units',raw)
save('search','n k a b valid max_error_units max_cost_units sum_cost_units',search)

# Post-protocol sensitivity: retain selected rules, perturb the useful model.
stress=[]
for n,name,k,a,b,p,reference,*_ in summary:
    if p!=9:
        continue
    for prob in [90,89,85]:
        err=0
        for bits in product(range(2),repeat=n):
            for i,c in enumerate(accumulate(bits),1):
                low,high=(0,9) if n==13 else (5,12)
                if low<=c and c+n-i<=high:
                    defect=True
                    break
                if c>high or c+n-i<low:
                    defect=False
                    break
                if i==k:
                    s=c if n==13 else max(c,i-c)
                    if s<=a or s>=b:
                        defect=s<=a
                        break
            if defect:
                m=sum(bits)
                err+=prob**m*(100-prob)**(n-m)
        risk=Fraction(err,100**n)
        if prob==90:
            assert risk==reference
        stress.append([n,name,prob,risk])
        print(n,name,prob,float(risk))
save('stress','n method p100 false_alarm',stress)
