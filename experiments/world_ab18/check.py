"""Independent generalized eigenproblem, rotation and derivative checks."""
import numpy as np
from scipy.linalg import eigvalsh
from run import torch, lag_matrix, penalty, MiniJEPA, episodes, normalize, METHODS, loss18

torch.manual_seed(18)
a,b=torch.randn(2,12,4,dtype=torch.double)
a,b=a-a.mean(0),b-b.mean(0)
q=torch.linalg.qr(torch.randn(4,4,dtype=torch.double)).Q
v=(a.T@a+b.T@b).numpy()/24+.01*np.eye(4)
cross=(a.T@b+b.T@a).numpy()/24
e=eigvalsh(cross,v)
np.testing.assert_allclose(torch.linalg.eigvalsh(lag_matrix(a,b)).numpy(),e,atol=1e-12)
for spec in (True,False):
    for j in (1,2):
        def fn(x,y):
            return penalty(lag_matrix(x,y),spec,j)
        torch.testing.assert_close(fn(a,b),fn(a@q,b@q))
        assert torch.autograd.gradcheck(fn,(a.clone().requires_grad_(),b.clone().requires_grad_()))
x=episodes(torch.Generator().manual_seed(18),128)
model=MiniJEPA()
d=normalize(torch.randn(16,4))
for method in METHODS:
    inp=x.clone().requires_grad_()
    loss,_,_=loss18(model,inp,d,method,.49)
    grads=torch.autograd.grad(loss,[inp,*model.parameters()])
    assert all(t.isfinite().all() for t in grads)
    assert bool(grads[0][2].norm()>0)==method.endswith('12')
print('Eigenvalues, rotation invariance, four gradient checks and eight input paths OK.')
