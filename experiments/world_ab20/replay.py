"""Exploratory matched-bank replay. No new label queries."""
import csv
import numpy as np
from run import ROOT, MiniJEPA, nn, torch, split, episode, normalize, objective, anchor_loss, direct


def fit(seed,source,loss_type,bank):
    torch.manual_seed(seed)
    model=MiniJEPA()
    model.encoder[0]=nn.Linear(14,32)
    head=nn.Linear(4,1)
    params=list(model.parameters())+list(head.parameters())
    opt=torch.optim.Adam(params,lr=.003)
    train_x,test_x,_=split(seed)
    gen=torch.Generator().manual_seed(seed+50000)
    chosen=bank[(bank['seed']==seed)&(bank['method']==source+'_active')]
    assert len(chosen)==64
    inputs=[]
    labels=[]
    for wave in range(4):
        subset=chosen[chosen['wave']==wave]
        order=np.argsort(np.abs(subset['logit']),kind='stable') if wave else np.arange(16)
        inputs.extend(subset['state'][order].tolist())
        labels.extend(subset['label'][order].tolist())
    xbank=train_x[inputs]
    targets=torch.tensor(labels,dtype=torch.float32)
    for i in range(300):
        n=(i//75+1)*16
        x=episode(train_x,gen)
        d=normalize(torch.randn((16,4),generator=gen))
        opt.zero_grad(set_to_none=True)
        loss,_=objective(model,x,d,'sig')
        extra,_=anchor_loss(head(model.encoder(xbank[:n])).flatten(),targets[:n],loss_type=='simple')
        (loss+extra).backward()
        torch.nn.utils.clip_grad_norm_(params,float('inf'),error_if_nonfinite=True)
        opt.step()
    weights=dict(model.state_dict())
    weights.update({'head.'+k:v for k,v in head.state_dict().items()})
    if source==loss_type:
        with np.load(ROOT/f'{seed}_{source}_active.npz') as ref:
            for k,v in weights.items():
                np.testing.assert_array_equal(ref[k],v.numpy())
    else:
        np.savez_compressed(ROOT/f'replay_{seed}_{source}_to_{loss_type}.npz',
                            **{k:v.numpy() for k,v in weights.items()})
    return direct(model,head,test_x)


if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    bank=np.genfromtxt(ROOT/'pool.csv',names=True,delimiter=',',dtype=None,encoding='utf8')
    bank=bank[~np.isnan(bank['label'])]
    with (ROOT/'replay.csv').open('w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['seed','source','simple','anchor','difference'])
        for seed in range(201000,201012):
            for source in ('anchor','simple'):
                s,a=[fit(seed,source,m,bank) for m in ['simple','anchor']]
                out.writerow([seed,source,s,a,a-s])
                f.flush()
                print(seed,source,a-s,flush=True)
