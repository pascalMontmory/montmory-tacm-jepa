"""LM-21. Reuse the LM-16 byte splits and validation code."""
import csv
import random
import sys
import time
from pathlib import Path
import torch
from torch.nn import functional as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lm16-20'))
from train import BOOKS,Decoder,corpus,frequencies,validate


@torch.no_grad()
def diagnostic(model,pool,freq,m):
    # Per-window gradient of the projection only, even when weights are tied.
    grads = []
    for b in pool.split(64):
        h = model(b[:,:64])
        d = model.head[0](h).softmax(-1)
        d.scatter_add_(2,b[:,1:,None],-torch.ones_like(d[:,:,:1]))
        grads.append(d.transpose(1,2) @ h / 64)
    g = torch.cat(grads)
    del grads
    z = (freq-freq.mean(0))[:,:,None]*m
    gap = z.mean(0).abs().max().item()
    assert gap<1e-6
    g.sub_(g.mean(0))
    def sq(x):
        return x.norm(dtype=torch.float64).item()**2/len(pool)
    raw,energy = sq(g),sq(z)
    cross = (g*z).sum(dtype=torch.float64).item()/len(pool)
    new = sq(g.add_(z))
    return raw,new,energy,cross,gap


def run(seed,arch,mode,pool,test,w,steps=256):
    torch.manual_seed(seed)
    model = Decoder(256)
    model.head[0].bias = None
    if arch=='tied':
        torch.nn.init.normal_(model.token.weight,std=.02)
        model.head[0].weight = model.token.weight
    opt = torch.optim.AdamW(model.parameters(),lr=.003)
    start = time.perf_counter()
    ids = torch.randint(len(pool),(steps,8),generator=torch.Generator().manual_seed(seed+1000))
    if mode=='matrix':
        freq = frequencies(pool)
        mean = freq.mean(0)
        m = torch.zeros(48)
    seconds = 0.
    for i,index in enumerate(ids,1):
        b = pool[index]
        opt.zero_grad(set_to_none=True)
        h = model(b[:,:64])
        loss = F.cross_entropy(model.head[0](h).flatten(0,1),b[:,1:].reshape(-1))
        loss.backward()
        if mode=='matrix':
            with torch.no_grad():
                model.head[0].weight.grad.addr_(freq[index].mean(0)-mean,m)
                m.lerp_(h.mean((0,1)),1. if i==1 else .1)
        opt.step()
        if i%64==0:
            seconds += time.perf_counter()-start
            vals = validate(model,test)
            stats = diagnostic(model,pool,freq,m) if i==steps and mode=='matrix' else ['']*5
            w.writerow([seed,arch,mode,i,seconds,*vals,*stats])
            start = time.perf_counter()


if __name__=='__main__':
    torch.set_num_threads(1)
    books,out,seed,shift = sys.argv[1:5]
    steps = int(sys.argv[5]) if len(sys.argv)>5 else 256
    seed = int(seed)
    pool,test = corpus(books,int(shift))
    order = [(a,m) for a in (('free','tied') if steps==256 else ('tied',)) for m in ('dense','matrix')]
    random.Random(seed+9000).shuffle(order)
    warm = Decoder(256)
    opt = torch.optim.AdamW(warm.parameters())
    warm.head[0](warm(pool[:8,:64])).mean().backward()
    opt.step()
    with open(Path(out)/f'{seed}.csv','x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['seed','arch','mode','step','seconds',*BOOKS,'raw','new','energy','cross','gap'])
        for arch,mode in order:
            run(seed,arch,mode,pool,test,writer,steps)
            f.flush()
            print(seed,arch,mode,flush=True)
