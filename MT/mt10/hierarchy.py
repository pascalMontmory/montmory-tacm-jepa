"""Hierarchical UTF-8 prediction with and without spectral projection."""
import codecs
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mt06'))
import measure as mt06
import numpy as np
from scipy.sparse import csr_matrix


RANKS = (16,32,64)
ALPHAS = (.3,1.,3.,10.,30.,100.)
SPANS = (6,8,12,16)


def contexts(raw):
    """Emit the key before consuming the next byte, even inside a code point."""
    decoder = codecs.getincrementaldecoder('utf8')()
    recent = older = previous = gap = word = ''
    singles = [bytes([v]) for v in range(256)]
    for b in raw:
        pending = decoder.getstate()[0]
        short = gap[-1:]+word
        long = previous+gap+word
        yield ((recent,pending),(short,pending),(long,pending),(older+long,pending))
        c = decoder.decode(singles[b])
        if c:
            recent = (recent+c)[-6:]
            if c.isalpha():
                word += c
            elif word:
                older,previous,gap,word = previous+gap,word,c,''
            else:
                gap += c


def index_keys(raw,cut,level,byte_only):
    table = {}
    codes = np.empty(len(raw),dtype=np.int32)
    if byte_only:
        n = SPANS[level]
        keys = (raw[max(i-n,0):i] for i in range(len(raw)))
    else:
        keys = (k[level] for k in contexts(raw))
    for i,k in enumerate(keys):
        if i<cut:
            codes[i] = table.setdefault(k,len(table))
        else:
            codes[i] = table.get(k,len(table))
    return codes,len(table)


def observations(data,cut,codes,size):
    # The final row is reserved for keys absent from the training split.
    x = csr_matrix((np.ones(cut),(codes[:cut],data[:cut])),shape=(size+1,256))
    x.sum_duplicates()
    query = codes[cut:]
    target = data[cut:]
    n = np.asarray(x.sum(axis=1)).ravel()[query]
    hits = np.asarray(x[query,target]).ravel()
    p = np.divide(hits,n,out=np.zeros_like(n),where=n>0)
    return x,n,p


def projected(x,query,target):
    # Eigenvectors of the 256 by 256 Gram matrix are the right singular vectors.
    root = x.sqrt()
    vals,v = np.linalg.eigh((root.T @ root).toarray())
    ids,inv = np.unique(query,return_inverse=True)
    basis = v[:,::-1][:,:max(RANKS)]
    coordinates = root[ids] @ basis
    for rank in RANKS:
        z = coordinates[:,:rank]
        norm = np.sum(z*z,axis=1)[inv]
        p = np.zeros(len(query))
        for i in range(0,len(query),8192):
            s = slice(i,i+8192)
            dot = np.einsum('ij,ij->i',z[inv[s]],basis[target[s],:rank])
            p[s] = dot*dot
        valid = norm>1e-20
        p = np.divide(p,norm,out=np.zeros_like(p),where=valid)
        assert np.isfinite(p).all() and p.max()<=1+1e-10
        yield rank,valid,p.clip(0,1)


def experiment(data,byte_only):
    cut,end = 8*len(data)//10,9*len(data)//10
    train = data[:cut]
    uni = (np.bincount(train,minlength=256)+1/256)/(cut+1)
    base = mt06.baselines(train,data[cut-8:],uni)['five']
    split = end-cut
    ranks = (0,) if byte_only else (0,*RANKS)
    current = {(rank,a):base for rank in ranks for a in ALPHAS}
    details = {}
    raw = data.tobytes()
    for level in range(4):
        codes,size = index_keys(raw,cut,level,byte_only)
        x,n,empirical = observations(data,cut,codes,size)
        def variants():
            yield 0,n>0,empirical
            if not byte_only:
                yield from projected(x,codes[cut:],data[cut:])
        for rank,valid,local in variants():
            effective = np.where(valid,n,0)
            for a in ALPHAS:
                key = rank,a
                current[key] = (effective*local+a*current[key])/(effective+a)
                bits = mt06.losses(current[key])
                details[key,level] = (size,int((n[split:]>0).sum()),int(valid[split:].sum()),
                                      bits[:split].mean(),bits[split:].mean())
    for method,options in ([('bytes',(0,))] if byte_only else
                            [('frequency',(0,)),('spectral',RANKS)]):
        grid = [(details[(r,a),3][-2],r,a) for r in options for a in ALPHAS]
        _,rank,alpha = min(grid)
        yield method,grid,rank,alpha,[details[(rank,alpha),j] for j in range(4)],base[split:]


def run(root,name,out):
    data = mt06.book(root/(name+'.txt'))
    with (out/(name+'.csv')).open('x') as f, (out/(name+'-grid.csv')).open('x') as g:
        writer,gridwriter = [csv.writer(handle,lineterminator='\n') for handle in (f,g)]
        writer.writerow('method rank alpha stage contexts seen valid validation test targets'.split())
        gridwriter.writerow('method rank alpha validation'.split())
        for byte_only in (True,False):
            for method,grid,r,a,rows,base in experiment(data,byte_only):
                for val,rank,alpha in grid:
                    gridwriter.writerow([method,rank,alpha,val])
                for i,row in enumerate(rows,1):
                    writer.writerow([method,r,a,i,*row,len(base)])
                print(name,method,r,a,mt06.losses(base).mean(),[round(row[-1],5) for row in rows],flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
