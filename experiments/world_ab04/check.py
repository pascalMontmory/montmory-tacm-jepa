import csv,math
from collections import defaultdict
def read(n):
 with open(n+'.csv') as f: yield from csv.DictReader(f)
for n in ('scores','rotated'):
 G=defaultdict(dict)
 for x in read(n):
  k=x.get('frame') or (x['n'],x['dim'],x['sigma'])
  key=k,x['code'],x['phase']
  s=int(x['seed'])
  assert s not in G[key]
  G[key][s]=x
 for (k,c,p),rows in G.items():
  start=(8100000 if n=='scores' else 8400000)+(p=='test')*100000
  assert set(rows)==set(range(start,start+(399 if p=='cal' else 512)))
 M=list(x)[list(x).index('tie')+1:]
 if n=='scores': M[-1]='certified'
 print(M)
 out={}
 for k in sorted(set(k for k,c,p in G)):
  print(k,end=' ')
  for m in M:
   if m=='certified':
    h=int(k[0])//2
    a=next(j for j in range(1,h+1) if sum(math.comb(h,i)*7**i*3**(h-i) for i in range(j,h+1))*20<10**h)
    b=None
    def alert(x): return int(x['heldout_hits'])>=a
   else:
    def score(x):return float(x[m]),float(x['tie'])
    a,b=min(sorted(map(score,G[k,c,'cal'].values()))[19] for c in ('E2','E3','E3u','E3r'))
    def alert(x):return score(x)<(a,b)
   for c in 'E1 E2 E3 E3m E3u E3r E4'.split():
    out[k,m,c]=a,b,sum(map(alert,G[k,c,'test'].values()))
   print(out[k,m,'E3m'][2],out[k,m,'E3'][2],end=' / ')
  print()
 if n=='scores':
  for x in read('summary'):
   a,b,z=out.pop(((x['n'],x['dim'],x['sigma']),x['method'],x['code']))
   assert float(x['cut'])==a and (float(x['tie_cut']) if x['tie_cut'] else None)==b and int(x['count'])==z and float(x['rate'])==z/512
  assert not out
for x in read('rotation_summary'):
 a,b,z=out.pop((x['frame'],x['method'],x['code']))
 assert float(x['cut'])==a and float(x['tie_cut'])==b and int(x['count'])==z and float(x['rate'])==z/512
assert not out
print('AB05 verified')
