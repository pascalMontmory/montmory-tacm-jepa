"""Next-byte spectral prediction. No gradient updates or fitted tokenizer."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key] = '1'

import csv
import hashlib
from pathlib import Path
import sys
import numpy as np


DIGEST = {name:sha for sha,name in (line.split() for line in
          Path(__file__).with_name('books.sha256').read_text().splitlines())}
RANKS = (8,16,32,64)
LENGTHS = (2,4,8)
MIX = (.1,.5,.9,.99)
BASE = ('uni','bi','tri','five')


def book(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==DIGEST[path.name]
    body = raw.replace(b'\r\n',b'\n').split(b'*** START OF',1)[1].split(b'\n',1)[1]
    assert b'*** END OF' in body
    return np.frombuffer(body.split(b'*** END OF',1)[0],dtype=np.uint8)


def codes(x,n):
    out = np.zeros(len(x)-n+1,dtype=np.int64)
    for i in range(n):
        out = (out<<8) + x[i:i+len(out)]
    return out


def lookup(keys,queries):
    values,counts = np.unique(keys,return_counts=True)
    loc = np.searchsorted(values,queries)
    loc = np.minimum(loc,len(values)-1)
    return np.where(values[loc]==queries,counts[loc],0)


def baselines(train,segment,uni):
    # First eight bytes in segment are context only.
    p = uni[segment[8:]]
    result = {'uni':p}
    for n in range(2,6):
        keys = codes(train,n)
        query = codes(segment,n)[9-n:]
        count = lookup(keys,query)
        total = lookup(keys>>8,query>>8)
        p = (count+10*p)/(total+10)
        if n!=4:
            result[{2:'bi',3:'tri',5:'five'}[n]] = p
    return result


def hankel(train):
    # Only observed byte rows are stored. Omitted rows/columns are exactly zero.
    alphabet,x = np.unique(train,return_inverse=True)
    x = x.astype(np.int64)
    m = len(alphabet)
    single = np.bincount(x)
    pair = np.bincount(x[:-1]*m+x[1:],minlength=m*m).reshape(m,m)
    triple = np.bincount((x[:-2]*m+x[1:-1])*m+x[2:],minlength=m**3).reshape(m,m,m)
    h = np.empty((m+1,m+1))
    h[0,0] = len(train)+1
    h[0,1:] = h[1:,0] = single
    h[1:,1:] = pair
    shifted = np.empty((m,m+1,m+1))
    shifted[:,0,0] = single
    shifted[:,:,0][:,1:] = pair.T
    shifted[:,0,1:] = pair
    shifted[:,1:,1:] = triple.transpose(1,0,2)
    return alphabet,h,shifted


def fit(train,rank):
    alphabet,h,shifted = hankel(train)
    u,d,vt = np.linalg.svd(h,full_matrices=False)
    assert d[rank-1]>1e-12*d[0]
    scale = np.sqrt(d[:rank])
    a = np.zeros((256,rank,rank))
    a[alphabet] = (u[:,:rank].T/scale[:,None]) @ shifted @ (vt[:rank].T/scale)
    read = np.zeros((rank,256))
    read[:,alphabet] = scale[:,None]*vt[:rank,1:]
    return u[0,:rank]*scale,a,read


def probabilities(model,segment,uni,lengths):
    start,a,read = model
    n = len(segment)-1
    # Row i holds the state after the suffix ending at segment[i].
    state = np.tile(start,(n,1))
    order = np.argsort(segment[:-1],kind='stable')
    groups = [(segment[g[0]],g) for g in np.split(order,np.flatnonzero(
              np.diff(segment[order]))+1)]
    for depth in range(1,max(lengths)+1):
        next_state = np.empty_like(state)
        for symbol,g in groups:
            next_state[g] = state[g-1] @ a[symbol]
        # The wrapped row never enters a scored suffix (depth <= 8).
        norms = np.linalg.norm(next_state,axis=1,keepdims=True)
        state = next_state/np.where(norms>0,norms,1.)
        if depth not in lengths:
            continue
        target = segment[8:]
        p = np.empty(len(target))
        negatives = fallback = 0
        for i in range(0,len(target),4096):
            scores = state[7+i:7+i+4096] @ read
            negatives += int((scores<0).sum())
            np.maximum(scores,0,out=scores)
            total = scores.sum(axis=1)
            bad = total==0
            fallback += int(bad.sum())
            scores[bad] = uni
            scores /= scores.sum(axis=1,keepdims=True)
            assert np.isfinite(scores).all()
            p[i:i+len(scores)] = scores[np.arange(len(scores)),target[i:i+len(scores)]]
        yield depth,p,negatives,fallback


def losses(p):
    assert np.all((p>0)&(p<=1))
    return -np.log2(p)


def mixture(method,w,p,base):
    return w*p+(1-w)*base['uni' if method=='spectral' else 'bi']


def evaluate(name,data,val,test,blocks):
    cut = 8*len(data)//10
    end = 9*len(data)//10
    train = data[:cut]
    uni = (np.bincount(train,minlength=256)+1/256)/(cut+1)
    segment = data[cut-8:end]
    base = baselines(train,segment,uni)
    choices = {}
    for rank in RANKS:
        model = fit(train,rank)
        for depth,p,_,_ in probabilities(model,segment,uni,LENGTHS):
            for method,weights in [('spectral',(.99,)),('hybrid',MIX)]:
                for w in weights:
                    score = losses(mixture(method,w,p,base)).mean()
                    val.writerow([name,method,rank,depth,w,len(p),score])
                    candidate = (score,rank,depth,w)
                    choices[method] = min(choices.get(method,candidate),candidate)
    segment = data[end-8:]
    base = baselines(train,segment,uni)

    def save(method,p,rank=0,depth=0,w=0,neg=0,fallback=0):
        bits = losses(p)
        test.writerow([name,method,cut,end-cut,len(p),rank,depth,w,bits.mean(),
                       rank+256*rank*rank+256*rank,neg,fallback])
        for i in range(0,len(p),1024):
            chunk = bits[i:i+1024]
            blocks.writerow([name,method,i,len(chunk),chunk.sum()])
        print(name,method,rank,depth,w,round(bits.mean(),5),flush=True)

    for method,p in base.items():
        save(method,p)
    for method,(_,rank,depth,w) in choices.items():
        _,p,neg,fallback = next(probabilities(fit(train,rank),segment,uni,[depth]))
        save(method,mixture(method,w,p,base),rank,depth,w,neg,fallback)


def run(root,out):
    out.mkdir()
    with (out/'validation.csv').open('x') as vf, (out/'test.csv').open('x') as tf, (out/'blocks.csv').open('x') as bf:
        val,test,blocks = [csv.writer(f,lineterminator='\n') for f in (vf,tf,bf)]
        val.writerow('book method rank context weight bytes bpb'.split())
        test.writerow('book method train validation bytes rank context weight bpb parameters negatives fallback'.split())
        blocks.writerow('book method offset bytes bits'.split())
        for name in DIGEST:
            evaluate(name,book(root/name),val,test,blocks)


if __name__ == '__main__':
    run(*map(Path,sys.argv[1:]))
