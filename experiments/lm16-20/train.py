"""One paired run of LM-16 through LM-20. One process and one CPU thread per seed."""
import csv
import hashlib
import random
import sys
import time
from pathlib import Path
import torch
from torch.nn import functional as F
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.lm01.run import Decoder
from experiments.lm08.run import BOOKS,HASH

MODES = ['iid','lm16','lm17','equal','lm18','lm19','lm20']


def corpus(folder,shift):
    train,test = [],[]
    for b in BOOKS:
        raw = (Path(folder)/(b+'.txt')).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==HASH[b]
        i = len(raw)//2+shift
        assert i>=0
        j = i+512*64+1+4096
        assert j+64*64+1<=len(raw)
        train.append(torch.tensor(list(raw[i:i+512*64+1])).unfold(0,65,64))
        test.append(torch.tensor(list(raw[j:j+64*64+1])).unfold(0,65,64))
    return torch.cat(train),torch.cat(test)


def logits(model,b):
    return model.head[0](model(b[:,:64]))


def frequencies(b):
    return torch.zeros(len(b),256).scatter_add_(1,b[:,1:],torch.full((len(b),64),1/64))


def allocation(model,pool,seed):
    rng = torch.Generator().manual_seed(seed+6000)
    var = []
    for j in range(4):
        grads = []
        for i in torch.randperm(512,generator=rng)[:8]:
            b = pool[512*j+int(i)][None]
            model.zero_grad(set_to_none=True)
            F.cross_entropy(logits(model,b)[0],b[0,1:]).backward()
            grads.append(torch.cat([p.grad.flatten() for p in model.parameters() if p.grad is not None]))
        var.append(torch.stack(grads).var(0).sum().item())
    n = [1]*4
    for _ in range(4):
        j = max(range(4),key=lambda j:var[j]/(n[j]*(n[j]+1)))
        n[j] += 1
    return n


@torch.no_grad()
def validate(model,test):
    model.eval()
    scores = [F.cross_entropy(logits(model,b).flatten(0,1),b[:,1:].reshape(-1)).item()
              for b in test.split(64)]
    model.train()
    return scores


@torch.no_grad()
def dispersion(model,pool,mode,table,freq):
    # All windows once, trace of population covariance of per-window bias gradients.
    raw = torch.cat([logits(model,b).softmax(-1).mean(1) for b in pool.split(64)])
    g = raw-freq
    corrected = raw-freq.mean(0) if mode=='lm16' else g-.5*(table-table.mean(0))
    torch.testing.assert_close(g.mean(0),corrected.mean(0),atol=1e-6,rtol=1e-5)
    return [x.var(0,unbiased=False).sum().item() for x in (g,corrected)]


def run(seed,mode,pool,test,writer):
    torch.manual_seed(seed)
    model = Decoder(256)
    opt = torch.optim.AdamW(model.parameters(),lr=.003)
    start = time.perf_counter()
    rng = torch.Generator().manual_seed(seed+1000)
    n = []
    table = None
    if mode in ('lm17','equal'):
        n = allocation(model,pool,seed) if mode=='lm17' else [2]*4
        ids = torch.cat([torch.randint(512,(256,k),generator=rng)+512*j for j,k in enumerate(n)],1)
        weights = torch.tensor([.25/k for k in n for _ in range(k)]).expand(256,-1)
    elif mode=='lm18':
        ids = torch.randperm(len(pool),generator=rng).view(256,8)
    elif mode=='lm19':
        f = frequencies(pool)
        ent = -(f*f.clamp_min(1e-12).log()).sum(1)
        prob = .5/len(pool)+.5*ent/ent.sum()
        ids = torch.multinomial(prob,2048,replacement=True,generator=rng).view(256,8)
        weights = 1/(8*len(pool)*prob[ids])
    else:
        ids = torch.randint(len(pool),(256,8),generator=rng)
    if mode in ('lm16','lm20'):
        freq = frequencies(pool)
        mean = freq.mean(0)
    if mode=='lm20':
        table = torch.zeros_like(freq)
    elapsed = 0.
    for i,index in enumerate(ids):
        b = pool[index]
        opt.zero_grad(set_to_none=True)
        scores = logits(model,b)
        losses = F.cross_entropy(scores.flatten(0,1),b[:,1:].reshape(-1),reduction='none').view(8,64).mean(1)
        loss = (losses*weights[i]).sum() if mode in ('lm17','equal','lm19') else losses.mean()
        loss.backward()
        with torch.no_grad():
            bias = model.head[0].bias.grad
            if mode=='lm16':
                bias.add_(freq[index].mean(0)-mean)
            if mode=='lm20':
                bias.sub_(.5*(table[index].mean(0)-table.mean(0)))
                observed = scores.softmax(-1).mean(1)-freq[index]
                for j,idx in enumerate(index):
                    table[idx] = observed[j]
        opt.step()
        if (i+1)%64==0:
            elapsed += time.perf_counter()-start
            vals = validate(model,test)
            diag = dispersion(model,pool,mode,table,freq) if mode in ('lm16','lm20') else ['','']
            writer.writerow([seed,mode,i+1,elapsed,''.join(map(str,n)),*vals,*diag])
            start = time.perf_counter()


if __name__=='__main__':
    torch.set_num_threads(1)
    folder,out,seed,shift = sys.argv[1:]
    seed = int(seed)
    pool,test = corpus(folder,int(shift))
    order = MODES.copy()
    random.Random(seed+9000).shuffle(order)
    # Exclude first-use initialization from the randomized runs.
    temp = Decoder(256)
    optimizer = torch.optim.AdamW(temp.parameters())
    logits(temp,pool[:8]).mean().backward()
    optimizer.step()
    with open(Path(out)/f'{seed}.csv','x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['seed','mode','step','seconds','allocation',*BOOKS,'raw','corrected'])
        for mode in order:
            run(seed,mode,pool,test,writer)
            f.flush()
            print(seed,mode,flush=True)
