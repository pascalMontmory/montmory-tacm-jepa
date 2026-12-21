"""MT-12: data-driven byte suffixes with prototype sharing."""
import csv
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'mt11'))
from mixture import read,NAMES,np,mt06
from scipy.sparse import csr_matrix,vstack

DEPTHS = (1,2,4,8,16)
MODES = ('full','pruned','merged','spectral')


def keys_at(data,depth,positions):
    # Fixed-width opaque keys preserve every byte, including trailing zeros.
    windows = np.lib.stride_tricks.sliding_window_view(data,depth)
    return windows[positions-depth].copy().view(f'V{depth}').ravel()


def fit(train,limit=16):
    counts = np.bincount(train,minlength=256)
    loo = (counts[train]-1+1/256)/len(train)
    pos = np.arange(len(train))
    rows = np.zeros(len(train),dtype=np.int64)
    levels = []
    for depth in range(1,limit+1):
        good = pos>=depth
        pos,rows = pos[good],rows[good]
        codes = 256*rows+train[pos-depth]
        _,first,inv,n = np.unique(codes,return_index=True,return_inverse=True,return_counts=True)
        allowed = n>=4
        if not allowed.any():
            break
        keys = keys_at(train,depth,pos[first[allowed]])
        take = allowed[inv]
        pos,rows = pos[take],(np.cumsum(allowed)-1)[inv[take]]
        n = n[allowed]
        y = train[pos]
        x = csr_matrix((np.ones(len(pos),dtype=np.int32),(rows,y)),shape=(len(n),256))
        x.sum_duplicates()
        c = np.asarray(x[rows,y]).ravel()
        distinct = np.diff(x.indptr)[rows]-(c==1)
        p = (c-1+distinct*loo[pos])/(n[rows]-1+distinct)
        gain = np.bincount(rows,weights=np.log2(p/loo[pos]),minlength=len(n))
        keep = gain>1.
        chosen = keep[rows]
        loo[pos[chosen]] = p[chosen]
        sort = np.argsort(keys)
        levels.append((keys[sort],x[sort],keep[sort]))
    return counts.astype(np.int32),levels


def merge(x):
    gcd = np.gcd.reduceat(x.data,x.indptr[:-1])
    packed = (x.data//np.repeat(gcd,np.diff(x.indptr))).astype(np.int64)*256+x.indices
    ids = np.empty(x.shape[0],dtype=np.int32)
    table,first = {},[]
    for i,(l,r) in enumerate(zip(x.indptr,x.indptr[1:])):
        key = packed[l:r].tobytes()
        if key not in table:
            table[key] = len(first)
            first.append(i)
        ids[i] = table[key]
    proto = x[first].copy()
    proto.data //= np.repeat(gcd[first],np.diff(proto.indptr))
    return ids,proto


def project(proto,ids,support,rank=64):
    mass = np.bincount(ids,weights=support)
    denom = np.asarray(proto.sum(axis=1)).ravel()
    root = proto.astype(float)
    root.data = np.sqrt(root.data*np.repeat(mass/denom,np.diff(root.indptr)))
    gram = (root.T@root).toarray()
    basis = np.linalg.eigh(gram)[1][:,-rank:].copy()
    z = root @ basis
    norm = np.linalg.norm(z,axis=1,keepdims=True)
    z /= np.where(norm>1e-10,norm,1.)
    z[norm[:,0]<=1e-10] = 0.
    return basis,z


def construct(levels,mode):
    keys,matrices = [],[]
    for names,x,keep in levels:
        mask = slice(None) if mode=='full' else keep
        keys.append(names[mask])
        matrices.append(x[mask])
    x = vstack(matrices,format='csr')
    support = np.asarray(x.sum(axis=1)).ravel().astype(np.int32)
    # Row counts at each depth, 256 unigram counts and byte keys.
    size = 4*(len(keys)+256)+sum(a.nbytes for a in keys)
    if mode in ('full','pruned'):
        ids,proto = None,x
    else:
        ids,proto = merge(x)
        size += ids.nbytes+support.nbytes
    if mode=='spectral':
        basis,z = project(proto,ids,support)
        distinct = np.diff(proto.indptr).astype(np.uint16)
        size += basis.nbytes+z.nbytes+distinct.nbytes
        values = (distinct,basis,z)
    else:
        # CSR with uint8 byte labels, int32 row pointers and int32 counts.
        values = (proto.indptr.astype(np.int32),proto.indices.astype(np.uint8),
                  proto.data.astype(np.int32))
        size += sum(a.nbytes for a in values)
    return keys,ids,support if ids is not None else None,values,proto.shape[0],size


def predict(model,counts,data,end,mode):
    keys,ids,support,values,_,_ = model
    y = data[end:]
    p = (counts[y]+1/256)/(int(counts.sum())+1)
    if mode=='spectral':
        distinct,basis,z = values
    else:
        ptr,cols,v = values
        proto = csr_matrix((v,cols,ptr),shape=(len(ptr)-1,256))
        totals = np.asarray(proto.sum(axis=1)).ravel()
        distinct = np.diff(ptr)
    offset = 0
    positions = np.arange(end,len(data))
    for depth in range(1,max(DEPTHS)+1):
        if depth<=len(keys) and len(keys[depth-1]):
            names = keys[depth-1]
            query = keys_at(data,depth,positions)
            indices = np.searchsorted(names,query).clip(max=len(names)-1)
            where = np.flatnonzero(names[indices]==query)
            row = offset+indices[where]
            offset += len(names)
            idx = row if ids is None else ids[row]
            n = totals[idx] if ids is None else support[row]
            d = distinct[idx].astype(float)
            if mode=='spectral':
                q = np.empty(len(idx))
                for i in range(0,len(idx),8192):
                    s = slice(i,i+8192)
                    q[s] = np.einsum('ij,ij->i',z[idx[s]],basis[y[where[s]]])**2
                n = np.where(np.any(z!=0,axis=1)[idx],n,0)
            elif len(idx):
                q = np.asarray(proto[idx,y[where]]).ravel()/totals[idx]
            else:
                q = np.empty(0)
            p[where] = (n*q+d*p[where])/(n+d)
        if depth in DEPTHS:
            yield depth,p.copy()


def run(main,extra,out,i):
    name = NAMES[i]
    data = read(main,extra,name)
    cut,end = len(data)*8//10,len(data)*9//10
    counts,levels = fit(data[:cut])
    with (out/(name[:-4]+'.csv')).open('x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('mode depth targets suffixes prototypes bytes bits max_error'.split())
        for mode in MODES:
            model = construct(levels,mode)
            keys,_,_,_,protos,size = model
            preds = dict(predict(model,counts,data,end,mode))
            if mode=='pruned':
                ref = preds
            for depth,p in preds.items():
                err = float(abs(ref[depth]-p).max()) if mode=='merged' else 0.
                assert err<1e-12
                bits = mt06.losses(p)
                writer.writerow([mode,depth,len(p),sum(map(len,keys)),protos,size,bits.sum(),err])
            print(name,mode,len(levels),sum(map(len,keys)),protos,size,round(bits.mean(),6),flush=True)


if __name__ == '__main__':
    for i in sys.argv[4:]:
        run(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),int(i))
