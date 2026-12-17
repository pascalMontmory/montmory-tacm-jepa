import numpy as np

families = "null scale correlation zero partial rank mixture modes heavy nonlinear joint subspace radial rare offset".split()


def batch(seed,n,d,f,h):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n,d))
    if f=='scale': x[:,0] *= 1+h
    if f=='correlation': x[:,1] = h*x[:,0]+np.sqrt(1-h*h)*x[:,1]
    if f=='zero': x.fill(0)
    if f=='partial': x[:,:d//2] *= 1-h
    if f=='rank': x[:,d//2:] = 0
    if f=='mixture': x[:,0] = h*rng.choice([-1,1],n)+np.sqrt(1-h*h)*x[:,0]
    if f=='modes': x = h*np.sign(x)+np.sqrt(1-h*h)*rng.normal(size=x.shape)
    if f=='heavy': x = rng.standard_t(3,x.shape)/np.sqrt(3)
    if f=='nonlinear': x[:,1] = (x[:,0]**2-1)/np.sqrt(2)
    if f=='joint': x[:,1] = x[:,0]*rng.choice([-1,1],n)
    if f=='subspace':
        v = rng.normal(size=d)
        x += h*np.outer(x@v,v)/(v@v)
    if f=='radial': x *= np.sqrt(d)/np.linalg.norm(x,axis=1,keepdims=True)
    if f=='rare': x[rng.random(n)<.03,0] += 8*h
    if f=='offset': x += h/np.sqrt(d)
    return x
