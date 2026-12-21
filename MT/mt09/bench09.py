"""MT-09. Matched local features and learned context-dependent weighting."""
import csv
from pathlib import Path
import sys
from time import process_time as clock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mt08'))
from bench08 import mt, np, torch, nn, F, Model, SEEDS, prior

METHODS = ('spectral','frequency','global','single')
STEPS = (128,512)
FIELDS = ('book seed method step init_cpu fit_cpu eval_cpu params buffer_bytes '
          'targets bits weight_mean weight_std').split()


def frequency(train,lookup):
    uni = (np.bincount(train,minlength=256)+1/256)/(len(train)+1)
    pairs = mt.codes(train,2)
    keys,index = np.unique(pairs[:-1],return_inverse=True)
    assert np.array_equal(lookup[keys].numpy(),np.arange(1,len(keys)+1))
    big = np.bincount(pairs,minlength=65536).reshape(256,256)
    big = (big+10*uni)/(big.sum(axis=1,keepdims=True)+10)
    tri = np.bincount(index*256+train[2:],minlength=len(keys)*256).reshape(-1,256)
    dist = (tri+big[keys%256])/(tri.sum(axis=1,keepdims=True)+1)
    return torch.tensor(np.log(np.vstack([uni,dist])),dtype=torch.float32)


class Mixer(nn.Module):
    def __init__(self,train,method,seed):
        super().__init__()
        assert method in METHODS
        torch.manual_seed(seed)
        self.net = Model('transformer')
        self.gate = nn.Linear(48,1)
        for layer in (self.net.head,self.gate):
            nn.init.zeros_(layer.weight)
            nn.init.zeros_(layer.bias)
        lookup,base = prior(train,'trigram',seed)
        if method=='frequency':
            other = frequency(train,lookup)
        elif method=='single':
            other = base.clone()
        else:
            keys,other = prior(train,'spectral',seed)
            assert torch.equal(keys,lookup)
        self.global_gate = method=='global'
        self.register_buffer('lookup',lookup)
        self.register_buffer('base',base)
        self.register_buffer('delta',other-base)

    def forward(self,x,first):
        assert first>=1
        z = self.net.encoder(x)[:,first:]
        weight = self.gate(torch.zeros_like(z) if self.global_gate else z).sigmoid()
        idx = self.lookup[256*x[:,first-1:-1]+x[:,first:]]
        logits = self.net.head(z)+self.base[idx]+weight*self.delta[idx]
        return logits,weight.squeeze(-1)


@torch.inference_mode()
def score(net,data,end):
    n = len(data)-end
    padded = F.pad(torch.from_numpy(data[end-17:].copy()).long(),(0,(-n)%16))
    windows = padded.unfold(0,33,16)
    assert torch.equal(windows[:,17:].flatten()[:n],padded[17:17+n])
    losses,weights = [],[]
    for batch in windows.split(256):
        logits,weight = net(batch[:,:32],16)
        losses.append(F.cross_entropy(logits.flatten(0,1),batch[:,17:].flatten(),
                                      reduction='none').double())
        weights.append(weight.flatten().double())
    bits = torch.cat(losses)[:n]/np.log(2)
    w = torch.cat(weights)[:n]
    assert len(bits)==len(w)==n and torch.isfinite(bits).all()
    return float(bits.sum()),float(w.mean()),float(w.std(unbiased=False))


def fit(data,cut,end,seed,method,stages=STEPS):
    begin = clock()
    net = Mixer(data[:cut],method,seed)
    opt = torch.optim.AdamW(net.parameters(),lr=.003)
    generator = torch.Generator().manual_seed(seed+100)
    windows = torch.from_numpy(data[:cut].copy()).long().unfold(0,33,1)
    params = sum(p.numel() for p in net.parameters())
    buffers = sum(p.numel()*p.element_size() for p in net.buffers())
    init = clock()-begin
    elapsed = init
    previous = 0
    for step in stages:
        begin = clock()
        net.train()
        for _ in range(previous,step):
            batch = windows[torch.randint(len(windows),(32,),generator=generator)]
            net.zero_grad(set_to_none=True)
            logits,_ = net(batch[:,:32],1)
            F.cross_entropy(logits.flatten(0,1),batch[:,2:].flatten()).backward()
            opt.step()
        elapsed += clock()-begin
        previous = step
        start = clock()
        metrics = score(net.eval(),data,end)
        yield step,init,elapsed,clock()-start,params,buffers,len(data)-end,*metrics


def run(root,book,out):
    data = mt.book(root/(book+'.txt'))
    cut,end = 8*len(data)//10,9*len(data)//10
    list(fit(np.tile(np.arange(128,dtype=np.uint8),4),400,450,0,'single',(2,)))
    with out.open('x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(FIELDS)
        for seed in SEEDS:
            for i in range(len(METHODS)):
                method = METHODS[(i+seed-SEEDS[0])%len(METHODS)]
                for r in fit(data,cut,end,seed,method):
                    writer.writerow([book,seed,method,*r])
                    f.flush()
                print(book,seed,method,round(r[2],3),round(r[7]/r[6],5),flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
