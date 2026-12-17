"""Independent singular-value evaluation of the SADL code branch."""
from baselines.core import *


def capacity(eigen):
    return np.log1p(9*eigen).mean()/np.log(10)


def whiten(x):
    u,s,_=np.linalg.svd((x-x.mean(0))/np.sqrt(len(x)),full_matrices=False)
    return u*(s/np.sqrt(s*s+.001*max(1e-6,np.mean(s*s)))),capacity(s*s/max(1e-6,np.mean(x*x)))


def supply(h,z):
    a,e=whiten(h)
    b,_=whiten(z)
    return min(e,capacity(np.linalg.svd(a.T@b,compute_uv=False)**2))


g=np.random.default_rng(16)
a=torch.nn.functional.normalize(torch.tensor(g.normal(size=(16,8)),dtype=torch.float32))
model=sadl(a)
for shift,roll in [(3,0),(0,1),(0,0)]:
    z=g.normal(size=(64,8))
    h=np.roll(z,roll,axis=0)+shift
    ht=torch.tensor(h,dtype=torch.float32,requires_grad=True)
    zt=torch.tensor(z,dtype=torch.float32)
    result=model(ht[:,None],zt[None])
    bridge=result['rvp_loss']/.01
    q=np.sqrt(np.clip(1-score(z@a.numpy().T).mean()/score(np.zeros((64,1)))[0],0,1)*whiten(z)[1])
    def penalty(x):
        return max(0,np.log(q+1e-6)-np.log(supply(x,z)+1e-6))**2
    np.testing.assert_allclose(bridge.item(),penalty(h),atol=2e-5)
    v=g.normal(size=h.shape)
    deriv=(penalty(h+1e-5*v)-penalty(h-1e-5*v))/2e-5
    actual=(torch.autograd.grad(bridge,ht)[0].numpy()*v).sum()
    np.testing.assert_allclose(deriv,actual,atol=2e-5)
    print(shift,roll,penalty(h),bridge.item(),deriv,actual)
