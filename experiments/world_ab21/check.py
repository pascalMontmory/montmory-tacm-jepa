"""Cross-check analytical head derivatives and the detached weighting rule."""
from run import torch, nn, weights, head_gradient, binary_cross_entropy_with_logits as bce

torch.manual_seed(21)
head=nn.Linear(4,1).double()
for i in range(32):
    h=torch.randn(48,4,dtype=torch.double,requires_grad=True)
    y=torch.randint(2,(48,)).double()
    dh=torch.randn(16,4,dtype=torch.double,requires_grad=True)
    dy=torch.randint(2,(16,)).double()
    logits=head(h).flatten()
    dl=head(dh).flatten()
    w,hits=weights(h,logits,y,dh,dl,dy)
    assert not w.requires_grad
    def grad(loss):
        return torch.cat([x.flatten() for x in torch.autograd.grad(loss,head.parameters(),retain_graph=True)])
    d=grad(bce(dl,dy))
    losses=bce(logits,y,reduction='none')
    grads=torch.stack([grad(loss) for loss in losses])
    torch.testing.assert_close(grads,head_gradient(h,logits,y))
    assert torch.equal(hits,(grads@d)>0)
    torch.testing.assert_close(w.mean(),w.new_tensor(1.))
    assert grad((w*losses).mean())@d>=grad(losses.mean())@d-1e-12
    (w*losses).mean().backward()
    assert dh.grad is None and h.grad is not None
print('32 independent autograd comparisons passed.')
