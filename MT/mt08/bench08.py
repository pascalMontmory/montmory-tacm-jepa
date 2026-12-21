"""MT-08. Transfer local distributions to a trainable residual language model."""
import csv
from pathlib import Path
import sys
from time import process_time as clock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mt07'))
from bench import mt, np, torch, nn, F, Model, SEEDS

METHODS = ('spectral','random','trigram','plain')
STEPS = (0,32,128,512)
FIELDS = 'book seed method step init_cpu fit_cpu eval_cpu params pairs targets bits'.split()


def prior(train,method,seed):
    uni = (np.bincount(train,minlength=256)+1/256)/(len(train)+1)
    pair = mt.codes(train,2)
    keys,index = np.unique(pair[:-1],return_inverse=True)
    lookup = np.zeros(65536,dtype=np.int64)
    lookup[keys] = np.arange(1,len(keys)+1)
    if method=='spectral':
        h,a,w = mt.fit(train,64)
        states = h @ a
        norm = np.linalg.norm(states,axis=1,keepdims=True)
        states /= np.where(norm>0,norm,1.)
        p = np.empty((len(keys),256))
        for b in np.unique(keys%256):
            where = np.flatnonzero(keys%256==b)
            z = states[keys[where]//256] @ a[b]
            norm = np.linalg.norm(z,axis=1,keepdims=True)
            z /= np.where(norm>0,norm,1.)
            p[where] = np.maximum(0,z @ w)
        p[p.sum(axis=1)==0] = uni
        p = .99*p/p.sum(axis=1,keepdims=True)+.01*uni
    elif method=='trigram':
        big = np.bincount(pair,minlength=65536).reshape(256,256)
        big = (big+10*uni)/(big.sum(axis=1,keepdims=True)+10)
        tri = np.bincount(index*256+train[2:],minlength=len(keys)*256).reshape(-1,256)
        p = (tri+10*big[keys%256])/(tri.sum(axis=1,keepdims=True)+10)
    else:
        assert method=='random'
        p = uni*np.exp(np.random.default_rng(seed).normal(0,.01,(len(keys),256)))
        p /= p.sum(axis=1,keepdims=True)
    assert np.all(p>0) and np.allclose(p.sum(axis=1),1)
    logits = np.log(np.vstack([uni,p]))
    return torch.from_numpy(lookup),torch.tensor(logits,dtype=torch.float32)


class Residual(nn.Module):
    def __init__(self,train,method,seed):
        super().__init__()
        torch.manual_seed(seed)
        self.net = Model('transformer')
        self.table = None
        if method!='plain':
            self.lookup,weights = prior(train,method,seed)
            self.table = nn.Embedding.from_pretrained(weights,freeze=False,padding_idx=0,sparse=True)
            nn.init.zeros_(self.net.head.weight)
            nn.init.zeros_(self.net.head.bias)

    def forward(self,x,first):
        # The first trained position is 1, so a full byte pair is always present.
        z = self.net.head(self.net.encoder(x)[:,first:])
        if self.table is not None:
            keys = 256*x[:,first-1:-1]+x[:,first:]
            z = z+self.table(self.lookup[keys])
        return z


@torch.inference_mode()
def score(net,data,end):
    n = len(data)-end
    padded = F.pad(torch.from_numpy(data[end-17:].copy()).long(),(0,(-n)%16))
    windows = padded.unfold(0,33,16)
    assert torch.equal(windows[:,17:].flatten()[:n],padded[17:17+n])
    losses = []
    for batch in windows.split(256):
        logits = net(batch[:,:32],16)
        losses.append(F.cross_entropy(logits.flatten(0,1),batch[:,17:].flatten(),
                                      reduction='none').double())
    bits = torch.cat(losses)[:n]/np.log(2)
    assert len(bits)==n and torch.isfinite(bits).all()
    return float(bits.sum())


def fit(data,cut,end,seed,method,stages=STEPS):
    begin = clock()
    net = Residual(data[:cut],method,seed)
    opt = torch.optim.AdamW(net.net.parameters(),lr=.003)
    tab = torch.optim.SGD(net.table.parameters(),lr=1.) if net.table is not None else None
    generator = torch.Generator().manual_seed(seed+100)
    windows = torch.from_numpy(data[:cut].copy()).long().unfold(0,33,1)
    params = sum(p.numel() for p in net.parameters())
    pairs = net.table.num_embeddings-1 if tab else 0
    init = clock()-begin
    elapsed = init
    previous = 0
    for step in stages:
        begin = clock()
        net.train()
        for i in range(previous,step):
            batch = windows[torch.randint(len(windows),(32,),generator=generator)]
            net.zero_grad(set_to_none=True)
            logits = net(batch[:,:32],1)
            loss = F.cross_entropy(logits.flatten(0,1),batch[:,2:].flatten())
            loss.backward()
            opt.step()
            if tab:
                if i==0:
                    row = int(net.table.weight.grad.coalesce().indices()[0,0])
                    before = net.table.weight[row].detach().clone()
                tab.step()
                if i==0:
                    assert row and not torch.equal(before,net.table.weight[row])
        elapsed += clock()-begin
        previous = step
        start = clock()
        bits = score(net.eval(),data,end)
        yield step,init,elapsed,clock()-start,params,pairs,len(data)-end,bits


def run(root,book,out):
    data = mt.book(root/(book+'.txt'))
    cut,end = 8*len(data)//10,9*len(data)//10
    # Warm up dense and sparse optimizers on synthetic data.
    list(fit(np.tile(np.arange(128,dtype=np.uint8),4),400,450,0,'random',(2,)))
    with out.open('x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(FIELDS)
        for seed in SEEDS:
            for i in range(len(METHODS)):
                method = METHODS[(i+seed-SEEDS[0])%len(METHODS)]
                for r in fit(data,cut,end,seed,method):
                    writer.writerow([book,seed,method,*r])
                    f.flush()
                print(book,seed,method,round(r[2],3),round(r[-1]/r[-2],5),flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
