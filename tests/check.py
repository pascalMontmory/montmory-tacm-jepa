import subprocess
import tempfile
from baselines.core import *
from engines.sources import ref
import reference, montmory_jax as m
import jax.numpy as jnp

gold = (ref/'golden-vectors.txt').read_bytes()
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(['cc',str(ref/'conformance_dump.c'),'-o',tmp+'/dump'],check=True)
    assert subprocess.check_output([tmp+'/dump']) == gold
rows = [[int(v,16) for v in l.split()] for l in gold.splitlines()]
assert len(rows)==1600
assert all(reference.at(s,l,i+1)==v and v>>11==u for s,l,i,v,u in rows)
def pair(a):
    return jnp.uint32(a),jnp.uint32(a>>32)
s,l,i,v,u = np.array(rows,dtype='uint64').T
lo,hi = m.lane_words(pair(s),pair(i),pair(l))
assert np.array_equal(np.asarray(lo)+(np.asarray(hi,dtype='uint64')<<32),v)
print('C Python JAX',len(rows),'OK')
torch.manual_seed(17)
x = torch.randn(32,8,requires_grad=True)
a = torch.nn.functional.normalize(torch.randn(256,8))
r = EppsPulley()(x@a.T).mean()
z = sig(x,a)
torch.testing.assert_close(r,z)
torch.testing.assert_close(torch.autograd.grad(r,x)[0],torch.autograd.grad(z,x)[0])
np.testing.assert_allclose(score((x@a.T).detach().numpy()).mean(),r.item(),rtol=1e-5)
print('SIGReg',r.item(),z.item(),'gradient OK')
b = sadl(a)
for shift in (0.,3.):
    h = (x.detach()+shift).requires_grad_()
    out = b(h[:,None],x[None])
    loss = out['rvp_loss']
    g = torch.autograd.grad(loss,(h,x),allow_unused=True)
    assert g[1] is None and g[0].isfinite().all()
    print('shift',shift,loss.item(),g[0].norm().item())
    if shift: assert g[0].norm()>0
assert b(torch.zeros_like(x)[:,None],torch.zeros_like(x)[None])['rvp_loss']==0
print('zero bridge OK')
from regularizers.moments import moment,spectral,radial
h=torch.randn(11,4,dtype=torch.double,requires_grad=True)
for fn in (moment,spectral,radial,lambda h:sig(h,a[:5,:4].double())):
    assert torch.autograd.gradcheck(fn,(h,))
print('finite differences OK')
