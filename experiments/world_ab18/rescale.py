"""Post-protocol witness. A compensating linear projection hides low signal in H."""
from itertools import product
from scipy.special import ndtr
import numpy as np

x=np.array(list(product([-1.,1.],repeat=4)))
for eps in [1.,.1,.01,.001]:
    h=x*np.array([1.,1.,eps,1.])
    z=h@np.diag([1.,1.,1/eps,1.])
    np.testing.assert_allclose(z,x,atol=1e-14)
    print(eps,ndtr(eps/(.1*h.std())))
