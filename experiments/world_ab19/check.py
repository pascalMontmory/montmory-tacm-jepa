"""Reconstruct anchor banks and check gradient routing."""
from run import torch, MiniJEPA, bank, anchor_loss, ENTROPY
import csv
from pathlib import Path

torch.manual_seed(19)
model=MiniJEPA()
head=torch.nn.Linear(4,1)
rows=[]
for seed in range(191000,191012):
    x,y=bank(seed,'anchor64')
    shuffled,perm=bank(seed,'shuffle64')
    assert torch.equal(shuffled,x) and torch.equal(y.sort().values,perm.sort().values)
    for n in (16,64):
        for prefix in ('simple','anchor'):
            a,b=bank(seed,prefix+str(n))
            assert torch.equal(a,x[:n]) and torch.equal(b,y[:n])
        rows.append([seed,n,len(torch.unique(a,dim=0)),int((b!=(a[:,2]>0)).sum())])
with Path(__file__).with_name('banks.csv').open('w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['seed','budget','states','flips'])
    out.writerows(rows)

loss,_=anchor_loss(head(model.encoder(x)).flatten(),y,False)
loss.backward()
assert loss>0 and all(p.grad is None for p in model.project.parameters())
assert all(p.grad.norm()>0 for p in model.encoder.parameters())
for n in [16,64]:
    p=torch.tensor([.49]*(3*n//8)+[.99]*(5*n//8))
    logits=torch.logit(p).requires_grad_()
    loss,ce=anchor_loss(logits,torch.ones(n),False)
    loss.backward()
    assert ce<ENTROPY and loss==0 and not logits.grad.count_nonzero()
    print(n,int((logits<0).sum()),float(ce.detach()),ENTROPY)
