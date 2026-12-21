"""One CPU process per book. Use recorded step counts to replay a run."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key] = '1'

import copy
import csv
from pathlib import Path
import sys
from time import process_time as clock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mt06'))
import measure as mt
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
LIMIT = 8.
SEEDS = (70,71,72)
FIELDS = 'book method seed steps cpu eval_cpu parameters train targets bits'.split()


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.token = nn.Embedding(256,48)
        self.position = nn.Parameter(torch.randn(32,48)*.02)
        self.norm = nn.LayerNorm(48)
        self.qkv = nn.Linear(48,144)
        self.mix = nn.Linear(48,48)
        self.ff = nn.Sequential(nn.LayerNorm(48),nn.Linear(48,96),
                                nn.GELU(),nn.Linear(96,48))
        self.output = nn.LayerNorm(48)

    def forward(self,x):
        b,t = x.shape
        z = self.token(x)+self.position[:t]
        q,k,v = self.qkv(self.norm(z)).reshape(b,t,3,4,12).permute(2,0,3,1,4)
        context = F.scaled_dot_product_attention(q,k,v,is_causal=True)
        z = z + self.mix(context.transpose(1,2).reshape(b,t,48))
        return self.output(z+self.ff(z))


class Model(nn.Module):
    def __init__(self,kind):
        super().__init__()
        self.encoder = Encoder()
        self.head = nn.Linear(48,256)
        self.jepa = kind=='jepa'
        if self.jepa:
            self.teacher = copy.deepcopy(self.encoder).requires_grad_(False)
            self.predictor = nn.Sequential(nn.Linear(48,96),nn.GELU(),nn.Linear(96,48))

    def loss(self,x,y):
        z = self.encoder(x)
        scores = self.head(z.detach() if self.jepa else z)
        loss = F.cross_entropy(scores.flatten(0,1),y.flatten())
        if self.jepa:
            with torch.no_grad():
                targets = self.teacher(torch.arange(256)[:,None])[:,0][y]
                targets = F.layer_norm(targets,(48,))
            loss = loss + F.mse_loss(self.predictor(z),targets)
        return loss

    @torch.no_grad()
    def update_teacher(self):
        if self.jepa:
            for t,p in zip(self.teacher.parameters(),self.encoder.parameters()):
                t.lerp_(p,.01)


def fit(train,method,seed,steps=None):
    begin = clock()
    torch.manual_seed(seed)
    generator = torch.Generator().manual_seed(seed+100)
    model = Model(method)
    opt = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=.003)
    windows = torch.from_numpy(train.copy()).long().unfold(0,33,1)
    done = 0
    elapsed = clock()-begin
    while steps is None or done<steps:
        # Keep a snapshot only near the deadline so the final partial step
        # can never affect the predictions.
        snapshot = None
        if steps is None and elapsed>LIMIT-.5:
            snapshot = {k:v.clone() for k,v in model.state_dict().items()}
        batch = windows[torch.randint(len(windows),(32,),generator=generator)]
        opt.zero_grad(set_to_none=True)
        model.loss(batch[:,:-1],batch[:,1:]).backward()
        opt.step()
        model.update_teacher()
        current = clock()-begin
        if steps is None and current>LIMIT:
            assert snapshot is not None
            model.load_state_dict(snapshot)
            break
        elapsed = current
        done += 1
    return model.eval(),done,elapsed


@torch.inference_mode()
def score(model,data,start):
    n = len(data)-start
    # Position 16 predicts the target at start, using inputs start-17:start.
    padded = F.pad(torch.from_numpy(data[start-17:].copy()).long(),(0,(-n)%16))
    windows = padded.unfold(0,33,16)
    assert torch.equal(windows[:,17:].flatten()[:n],padded[17:17+n])
    values = []
    for batch in windows.split(256):
        logits = model.head(model.encoder(batch[:,:32])[:,16:])
        nll = F.cross_entropy(logits.flatten(0,1),batch[:,17:].flatten(),reduction='none')
        values.append(nll.double())
    bits = torch.cat(values)[:n]/np.log(2)
    assert len(bits)==n and torch.isfinite(bits).all()
    return float(bits.sum())


def run(root,book,out,record=None):
    data = mt.book(root/(book+'.txt'))
    cut,end = 8*len(data)//10,9*len(data)//10
    train = data[:cut]
    original = {}
    if record:
        with record.open() as f:
            original = {(r['method'],int(r['seed'])):int(r['steps']) for r in csv.DictReader(f)}
    # Warm up on synthetic bytes only.
    for method in ('transformer','jepa'):
        fit(np.arange(128,dtype=np.uint8),method,0,2)
    with out.open('x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(FIELDS)
        def save(method,seed,steps,cpu,eval_cpu,params,bits):
            writer.writerow([book,method,seed,steps,cpu,eval_cpu,params,cut,len(data)-end,bits])
            f.flush()
            print(book,method,seed,steps,round(cpu,3),round(bits/(len(data)-end),5),flush=True)
        begin = clock()
        uni = (np.bincount(train,minlength=256)+1/256)/(cut+1)
        model = mt.fit(train,64)
        cpu = clock()-begin
        assert cpu<=LIMIT
        begin = clock()
        _,p,_,_ = next(mt.probabilities(model,data[end-8:],uni,[2]))
        bits = mt.losses(.99*p+.01*uni[data[end:]]).sum()
        save('spectral',-1,1,cpu,clock()-begin,sum(a.size for a in model)+len(uni),bits)
        for seed in SEEDS:
            for method in ('transformer','jepa'):
                budget = original[method,seed] if record else None
                net,done,cpu = fit(train,method,seed,budget)
                params = sum(p.numel() for p in net.parameters() if p.requires_grad)
                begin = clock()
                bits = score(net,data,end)
                save(method,seed,done,cpu,clock()-begin,params,bits)


if __name__ == '__main__':
    run(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]),
        Path(sys.argv[4]) if len(sys.argv)>4 else None)
