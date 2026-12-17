"""Native device gate, semantic Pallas check and separate JAX forward/backward."""
import sys, time, os
from pathlib import Path
import numpy as np
import jax
import jax.numpy as j

backend=jax.default_backend()
print(jax.__version__,backend,jax.device_count())
assert backend==sys.argv[1]
src=Path(os.environ.get("TJ_SRC",".external"))/"montmory-prng-research/studies/jax-port-2026-10-21/montmory-jax-check"
sys.path.insert(0,str(src.resolve()))
import montmory_jax as m
if backend in ('cpu','tpu'):
    actual=m.generate_pallas(37,4090,1024,interpret=backend=='cpu')
    for a,b in zip(actual,m.generate(37,4090,1024)):
        np.testing.assert_array_equal(a,b)
    print('Pallas words OK', 'interpreted' if backend=='cpu' else 'native')


def objective(x,key):
    a=jax.random.normal(key,(16,32))
    y=x@(a/j.linalg.norm(a,axis=1,keepdims=True)).T
    t=j.linspace(0,3,17)
    phi=j.exp(-.5*t**2)
    w=(.375*phi).at[j.array([0,16])].multiply(.5)
    u=y[:,:,None]*t
    loss=((j.cos(u).mean(0)-phi)**2+j.sin(u).mean(0)**2)@w
    mu=x.mean(0)
    ctrl=((t*phi)**2@w)*(y.mean(0)**2-j.mean(mu**2))/j.maximum(1.,mu@mu)
    return len(x)*j.mean(loss-ctrl)


step=jax.jit(jax.value_and_grad(objective))
x=jax.random.normal(jax.random.key(33),(64,32))
for i in range(6):
    key=jax.random.key(71+i)
    start=time.perf_counter()
    val,grad=jax.block_until_ready(step(x,key))
    dt=time.perf_counter()-start
    assert j.isfinite(grad).all()
    print(i,float(val),float(j.linalg.norm(grad)),dt)
