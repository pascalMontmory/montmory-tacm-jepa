"""Model wiring, SADL endpoint equality and contrast derivative."""
from run import MiniJEPA, objective, episodes, normalize, torch, corr, METHODS

torch.manual_seed(16)
x=episodes(torch.Generator().manual_seed(7),128)
a=normalize(torch.randn(16,4))
model=MiniJEPA()
stats={}
for name in METHODS:
    inp=x.clone().requires_grad_()
    loss,stats[name]=objective(model,inp,a,name)
    grad,*params=torch.autograd.grad(loss,[inp,*model.parameters()])
    assert all(t.isfinite().all() for t in [grad,*params])
    assert grad[0].norm()>0 and grad[1].norm()>0
    assert bool(grad[2].norm()>0)==(name=='contrast')
torch.testing.assert_close(stats['sig'][1],stats['sadl'][1])
v=torch.randn(11,4,dtype=torch.double,requires_grad=True)
assert torch.autograd.gradcheck(corr,(v,v.detach().roll(1,0).requires_grad_()))
print('Five gradient paths, SIGReg endpoint and correlation derivative OK.')
