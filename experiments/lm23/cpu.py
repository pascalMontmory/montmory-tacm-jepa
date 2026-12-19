"""One CPU clock per single-threaded worker. Validation time is suspended."""
import csv
import random
import sys
import time
from pathlib import Path
import torch
from torch.nn import functional as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lm22'))
from run import BOOKS,Decoder,coefficient,corpus,frequencies,validate


def train(seed,mode,pool,test,w):
    torch.manual_seed(seed)
    model = Decoder(256)
    model.head[0].bias = None
    torch.nn.init.normal_(model.token.weight,std=.02)
    model.head[0].weight = model.token.weight
    opt = torch.optim.AdamW(model.parameters(),lr=.003)
    wall = time.perf_counter()
    start = time.process_time()
    ids = torch.randint(len(pool),(8192,8),generator=torch.Generator().manual_seed(seed+1000))
    if mode!='dense':
        freq = frequencies(pool)
        mean = freq.mean(0)
        m = torch.zeros(48)
    c = v = 0.
    target = 2
    used = time.process_time()-start
    for i,index in enumerate(ids,1):
        before = used
        alpha = coefficient(mode,i,c,v)
        b = pool[index]
        opt.zero_grad(set_to_none=True)
        h = model(b[:,:64])
        loss = F.cross_entropy(model.head[0](h).flatten(0,1),b[:,1:].reshape(-1))
        loss.backward()
        if mode!='dense':
            with torch.no_grad():
                grad = model.head[0].weight.grad
                df = freq[index].mean(0)-mean
                if mode=='adaptive':
                    c = .95*c-.05*(df @ (grad @ m)).item()
                    v = .95*v+.05*(df.dot(df)*m.dot(m)).item()
                if alpha:
                    grad.addr_(df,m,alpha=alpha)
                m.lerp_(h.mean((0,1)),1. if i==1 else .1)
        opt.step()
        now = time.process_time()
        used = now-start
        if used>=target:
            end = time.perf_counter()
            vals = validate(model,test)
            w.writerow([seed,mode,target,i,before,used,end-wall,*vals])
            if target==4:
                return
            target = 4
            wall += time.perf_counter()-end
            start += time.process_time()-now
    raise RuntimeError('Ran out of draws')


if __name__=='__main__':
    torch.set_num_threads(1)
    books,out,seed,shift = sys.argv[1:]
    seed = int(seed)
    pool,test = corpus(books,int(shift))
    order = ['dense','fixed','adaptive']
    random.Random(seed+9000).shuffle(order)
    warm = Decoder(256)
    opt = torch.optim.AdamW(warm.parameters())
    warm.head[0](warm(pool[:8,:64])).mean().backward()
    opt.step()
    with open(Path(out)/f'{seed}.csv','x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['seed','mode','budget','steps','before','cpu','wall',*BOOKS])
        for mode in order:
            train(seed,mode,pool,test,writer)
            f.flush()
            print(seed,mode,flush=True)
