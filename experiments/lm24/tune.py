"""Full-parameter SGD at fixed step count. Restore the checkpoint for each arm."""
import csv
import sys
import time
from pathlib import Path
import torch
from torch.nn import functional as F
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.lm08.run import BOOKS,load,read_ids

LR = .0001


@torch.no_grad()
def evaluate(model,test):
    vals = []
    for book in test:
        x = model.model(book[:,:64],use_cache=False).last_hidden_state
        vals.append(F.cross_entropy(model.lm_head(x).flatten(0,1),book[:,1:].reshape(-1)).item())
    return vals


def train(model,seqs,offset,seed,mode,w):
    pool = torch.tensor([s[i:i+65] for s in seqs for i in range(offset,offset+512,64)])
    test = torch.tensor([[s[i:i+65] for i in (offset+1024,offset+1088)] for s in seqs])
    order = torch.randint(32,(12,),generator=torch.Generator().manual_seed(seed))
    model.requires_grad_(True).eval()
    weight = model.lm_head.weight
    params = list(model.parameters())
    assert weight is model.model.embed_tokens.weight and model.lm_head.bias is None
    assert len(params)==272 and sum(p.numel() for p in params)==134515008
    opt = torch.optim.SGD(params,lr=LR)
    def report(step,seconds,first_change):
        vals = evaluate(model,test)
        w.writerow([offset,seed,mode,step,seconds,first_change,*vals])
        print(offset,seed,mode,step,sum(vals)/4,seconds,flush=True)
    report(0,0.,0.)
    start = time.perf_counter()
    if mode=='corrected':
        pilot = torch.tensor([s[offset-512:offset-448] for s in seqs])
        with torch.no_grad():
            m = model.model(pilot,use_cache=False).last_hidden_state.mean((0,1))
        freq = torch.zeros(32,49152).scatter_add_(1,pool[:,1:],torch.full((32,64),1/64))
        centered = freq-freq.mean(0)
        assert centered.sum(0).abs().max()==0
    elapsed = 0.
    for i,idx in enumerate(order,1):
        b = pool[idx]
        opt.zero_grad(set_to_none=True)
        h = model.model(b[None,:64],use_cache=False).last_hidden_state[0]
        loss = F.cross_entropy(model.lm_head(h),b[1:])
        loss.backward()
        assert all(p.grad is not None for p in params)
        with torch.no_grad():
            if mode=='corrected':
                weight.grad.addr_(centered[idx],m,alpha=.66)
                m.lerp_(h.mean(0),.1)
            if i==1:
                elapsed += time.perf_counter()-start
                before = weight.detach().clone()
                expected = before.add(weight.grad,alpha=-LR)
                assert all(torch.isfinite(p.grad).all() for p in params)
                start = time.perf_counter()
            opt.step()
            if i==1:
                elapsed += time.perf_counter()-start
                torch.testing.assert_close(weight,expected,rtol=0,atol=1e-8)
                first_change = (weight-before).norm().item()
                assert first_change>0
                del before,expected
                start = time.perf_counter()
        if i%6==0:
            elapsed += time.perf_counter()-start
            report(i,elapsed,first_change)
            start = time.perf_counter()
    opt.zero_grad(set_to_none=True)


def run(books,folder,out):
    torch.set_num_threads(4)
    model,tok = load(Path(folder))
    seqs = [read_ids(Path(books)/(b+'.txt'),b,tok)[1] for b in BOOKS]
    original = {k:v.clone() for k,v in model.state_dict().items()}
    with open(out,'x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['offset','seed','mode','step','seconds','first_change',*BOOKS])
        for offset,first in [(24576,1101),(30720,1201)]:
            for seed in [first,first+1]:
                for mode in (['dense','corrected'] if seed==first else ['corrected','dense']):
                    model.load_state_dict(original)
                    train(model,seqs,offset,seed,mode,writer)
                    f.flush()


if __name__=='__main__':
    run(*sys.argv[1:])
