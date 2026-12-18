"""Exploratory post-pilot checks, separate from the main measurements."""
from collections import Counter
import csv
from itertools import product
from pathlib import Path
import numpy as np

# Each 8-bit path weight out of 4 * 10^6, before sampling the fair secret.
visible=Counter()
masked=Counter()
for b in product((-1,1), repeat=8):
    weight=1
    for i in range(2,len(b)):
        weight*=9 if b[i]==b[i-2] else 1
    for key in (-1,1):
        visible[b,b[2]]+=weight
        masked[tuple(key*v for v in b),b[2]]+=weight
assert sum(visible.values())==sum(masked.values())==8000000
for path in product((-1,1), repeat=8):
    assert sum(visible[path,y] for y in (-1,1))==sum(masked[path,y] for y in (-1,1))
    assert masked[path,1]==masked[path,-1]
print('8-step paths: 256/256 equal latent masses and exactly balanced masked labels')

with (Path(__file__).parent/'noise.csv').open('w') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['seed','delta','sigma','correct','n'])
    for seed in range(7500000,7500032):
        rng=np.random.default_rng(seed)
        a,b=rng.choice([-1,1],(2,8192))
        target=b*np.where(rng.random(len(a))<.9,1,-1)
        noise=rng.normal(size=len(a))
        for d in (.5,.1,.01,.001):
            for sd in (0.,.01,.1):
                # De-normalize then decode the closest of the four codewords.
                x=a+d*b+noise*sd*np.sqrt(1+d*d)
                guess=np.where(x>np.sign(x),1,-1)
                writer.writerow([seed,d,sd,np.sum(guess==target),len(a)])
arr=np.genfromtxt(Path(__file__).parent/'noise.csv',delimiter=',',skip_header=1)
for d in (.5,.1,.01,.001):
    print(d, 'MSE gap',.9604*d*d/(1+d*d),'accuracies',
          [round(float(arr[(arr[:,1]==d)&(arr[:,2]==s),3].mean()/8192),5) for s in (0.,.01,.1)])
