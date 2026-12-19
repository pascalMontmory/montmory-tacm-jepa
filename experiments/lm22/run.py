"""LM-22. Coefficients use past batches exclusively."""
import csv
import random
import sys
import time
from pathlib import Path
import torch
from torch.nn import functional as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lm21'))
from paired import BOOKS,Decoder,corpus,frequencies,validate

MODES = ['dense','fixed','fade','adaptive','both']


def coefficient(mode,i,c,v):
    if mode=='dense':
        return 0.
    b = 1.
    if mode in ('adaptive','both') and i>64:
        b = min(1.,max(0.,c/v)) if v>0 else 0.
    if mode in ('fade','both'):
        b *= max(0.,min(1.,(768-i)/512))
    return b


def run(seed,mode,pool,test,w):
    torch.manual_seed(seed)
    model = Decoder(256)
    model.head[0].bias = None
    torch.nn.init.normal_(model.token.weight,std=.02)
    model.head[0].weight = model.token.weight
    opt = torch.optim.AdamW(model.parameters(),lr=.003)
    start = time.perf_counter()
    ids = torch.randint(len(pool),(1024,8),generator=torch.Generator().manual_seed(seed+1000))
    if mode!='dense':
        freq = frequencies(pool)
        mean = freq.mean(0)
        m = torch.zeros(48)
    c = v = elapsed = 0.
    weights = []
    for i,index in enumerate(ids,1):
        alpha = coefficient(mode,i,c,v)
        weights.append(alpha)
        b = pool[index]
        opt.zero_grad(set_to_none=True)
        h = model(b[:,:64])
        loss = F.cross_entropy(model.head[0](h).flatten(0,1),b[:,1:].reshape(-1))
        loss.backward()
        if mode!='dense' and not (i>=768 and mode in ('fade','both')):
            with torch.no_grad():
                grad = model.head[0].weight.grad
                df = freq[index].mean(0)-mean
                if mode in ('adaptive','both'):
                    c = .95*c-.05*(df @ (grad @ m)).item()
                    v = .95*v+.05*(df.dot(df)*m.dot(m)).item()
                if alpha:
                    grad.addr_(df,m,alpha=alpha)
                m.lerp_(h.mean((0,1)),1. if i==1 else .1)
        opt.step()
        if i%64==0:
            elapsed += time.perf_counter()-start
            vals = validate(model,test)
            w.writerow([seed,mode,i,elapsed,*vals,sum(weights)/64,weights.count(0.),
                        weights.count(1.),weights[0],c,v])
            weights.clear()
            start = time.perf_counter()


if __name__=='__main__':
    torch.set_num_threads(1)
    books,out,seed,shift = sys.argv[1:]
    seed = int(seed)
    pool,test = corpus(books,int(shift))
    order = MODES.copy()
    random.Random(seed+9000).shuffle(order)
    warm = Decoder(256)
    opt = torch.optim.AdamW(warm.parameters())
    warm.head[0](warm(pool[:8,:64])).mean().backward()
    opt.step()
    with open(Path(out)/f'{seed}.csv','x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['seed','mode','step','seconds',*BOOKS,'alpha','zeros','ones','first','C','V'])
        for mode in order:
            run(seed,mode,pool,test,writer)
            f.flush()
            print(seed,mode,flush=True)
