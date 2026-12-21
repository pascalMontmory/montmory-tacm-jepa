"""Variable-context mixtures. All routing keys precede the predicted byte."""
import csv
import hashlib
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'mt10'))
from hierarchy import contexts, index_keys, observations, projected, mt06, np

EXTRA = {name:sha for sha,name in (r.split() for r in (ROOT/'mt10/extra.sha256').read_text().splitlines())}
NAMES = list(mt06.DIGEST)+list(EXTRA)
SOURCES = ['five','b6','b8','b12','b16','chars','prefix','word','phrase']


def read(main,extra,name):
    if name not in EXTRA:
        return mt06.book(main/name)
    raw = (extra/name).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==EXTRA[name]
    raw = raw.replace(b'\r\n',b'\n')
    if name!='tacm-lm01.txt':
        raw = raw.split(b'*** START OF',1)[1].split(b'\n',1)[1].split(b'*** END OF',1)[0]
    return np.frombuffer(raw,dtype=np.uint8)


def routes(longest,length,phrase):
    return longest*12 + np.searchsorted([1,3,6],length,side='right')*3 + np.searchsorted(
        [1,4],phrase,side='right')


def lengths(raw):
    for keys in contexts(raw):
        token = keys[1][0]
        yield len(token)-int(bool(token) and not token[0].isalpha())


def features(data,cut):
    train = data[:cut]
    raw = data.tobytes()
    uni = (np.bincount(train,minlength=256)+1/256)/(cut+1)
    base = mt06.baselines(train,data[cut-8:],uni)['five']
    spec,freq = [base],[base]
    longest = np.zeros(len(base),dtype=np.int64)
    for byte_only in (True,False):
        for level in range(4):
            codes,size = index_keys(raw,cut,level,byte_only)
            x,n,p = observations(data,cut,codes,size)
            direct = (n*p+base)/(n+1)
            freq.append(direct)
            if byte_only:
                longest[n>=2] = level+1
                spec.append(direct)
            else:
                valid,q = next((v,p) for r,v,p in projected(x,codes[cut:],data[cut:]) if r==64)
                count = n*valid
                spec.append((count*q+base)/(count+1))
                if level==3:
                    phrase = n
    length = np.fromiter(lengths(raw),dtype=np.int64)[cut:]
    return np.column_stack(spec),np.column_stack(freq),longest,routes(longest,length,phrase)


def em(p,group,size,prior,mass):
    """Fit one mixture per group. p contains only the observed outcome's probabilities."""
    weights = np.tile(prior,(size,1))
    for _ in range(32):
        responsibilities = p*weights[group]
        responsibilities /= responsibilities.sum(axis=1,keepdims=True)
        counts = np.stack([np.bincount(group,weights=v,minlength=size) for v in responsibilities.T],axis=1)
        weights = counts + mass*prior
        weights /= weights.sum(axis=1,keepdims=True)
    return weights


def fit(p,group,size):
    assert np.all((p>0)&(p<=1))
    k = p.shape[1]
    fixed = em(p,np.zeros(len(p),dtype=int),1,np.full(k,1/k),1.)
    return fixed,em(p,group,size,fixed[0],256.)


def models(spec,freq,longest,group,split):
    for name,p,g,k in [('spectral',spec,group,60),('frequency',freq,group,60),
                        ('bytes',freq[:,:5],longest,5)]:
        fixed,local = fit(p[:split],g[:split],k)
        test = p[split:]
        if name!='bytes':
            yield name+'_global',test,fixed,np.zeros(len(test),dtype=int)
        yield name+'_local',test,local,g[split:]
        if name=='spectral':
            yield 'hard',test,np.eye(9)[local.argmax(axis=1)],g[split:]


def run(main,extra,out,idx):
    name = NAMES[idx]
    data = read(main,extra,name)
    cut,end = 8*len(data)//10,9*len(data)//10
    split = end-cut
    inputs = features(data,cut)
    with (out/(name[:-4]+'-blocks.csv')).open('x') as bf, (out/(name[:-4]+'-weights.csv')).open('x') as wf:
        blocks,weights = [csv.writer(f,lineterminator='\n') for f in (bf,wf)]
        blocks.writerow('model offset targets bits'.split())
        weights.writerow(['model','group','positions',*SOURCES])
        for method,p,w,g in models(*inputs,split):
            losses = mt06.losses(np.sum(p*w[g],axis=1))
            for i in range(0,len(losses),1024):
                part = losses[i:i+1024]
                blocks.writerow([method,i,len(part),part.sum()])
            for j,count in enumerate(np.bincount(g,minlength=len(w))):
                weights.writerow([method,j,count,*w[j],*([0.]*(9-w.shape[1]))])
            print(name,method,round(losses.mean(),6),flush=True)


if __name__ == '__main__':
    for idx in sys.argv[4:]:
        run(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),int(idx))
