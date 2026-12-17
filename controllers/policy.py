import numpy as np


def policy(x, a, name, rng):
    k,d = a.shape
    axes = np.eye(d)
    p = np.ones(d)/d
    if name in ("adaptive","memory","ipw"):
        r = abs((x*x).mean(0)-1)
        p = .4/d + .6*r/max(r.sum(),1e-12) if r.sum()>1e-12 else p
    state = rng.choice(d,p=p)
    weights = np.ones(k)
    counts = np.zeros(d)
    reward = np.zeros(d)
    for i in range(k):
        q = p
        if name in ("sticky","memory","ipw"):
            q = .65*p + .35*axes[state]
        elif name == "bandit":
            index = reward/(counts+1)+np.sqrt(2*np.log(i+2)/(counts+1))
            q = .4/d+.6*axes[np.argmax(index)]
        state = rng.choice(d,p=q)
        if name=="ipw":
            weights[i] = 1/(d*q[state])
        a[i] = axes[state]
        if name=="bandit":
            reward[state] += abs(np.mean(x[:,state]**2)-1)
            counts[state] += 1
    return a,weights
