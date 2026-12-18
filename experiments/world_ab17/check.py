"""Gradient control and held-out-input checks, independent of the trial."""
from run import torch, normalize, episodes, MiniJEPA, control, step_loss, METHODS, corr, sig

torch.manual_seed(17)
model=MiniJEPA()
g=torch.Generator().manual_seed(1717)
x=episodes(g,128)
d=normalize(torch.randn((16,4),generator=g))
for method in METHODS:
    inp=x.clone().requires_grad_()
    loss,_,_,_,_=step_loss(model,inp,d,method,.49)
    grads=torch.autograd.grad(loss,[inp,*model.parameters()])
    assert all(t.isfinite().all() for t in grads)
    assert grads[0][2].count_nonzero()==0
    assert grads[0][0].norm()>0 and grads[0][1].norm()>0
    if method=='reactive':
        _,z,p=model(inp[:2])
        c=corr(*z)
        v=.25+1.5*(c-.49)
        potential=(v.relu().square()-(v-.5).relu().square())/3
        loss2=(p-z[1]).square().mean()+.03*sig(z[0],d)+potential
        for a,b in zip(grads,torch.autograd.grad(loss2,[inp,*model.parameters()])):
            torch.testing.assert_close(a,b,rtol=1e-4,atol=2e-6)
for c in torch.linspace(-1.,1.,201,dtype=torch.double):
    c.requires_grad_()
    v=.25+1.5*(c-.49)
    potential=(v.relu().square()-(v-.5).relu().square())/3
    assert abs(torch.autograd.grad(potential,c)[0].item()-control('reactive',c.item(),.49)[0])<1e-12
print('All 8 gradient paths and 201 reactive potential derivatives checked.')
