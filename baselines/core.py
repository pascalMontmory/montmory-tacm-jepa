import numpy as np
import torch
from engines import sources
import importlib.util
spec = importlib.util.spec_from_file_location("sadl_upstream", sources.root/"SADL/src/model/collapse_study/regularizers.py")
upstream = importlib.util.module_from_spec(spec)
spec.loader.exec_module(upstream)
CanonicalCapacityMatching = upstream.CanonicalCapacityMatching
from lejepa.univariate import EppsPulley

t = np.linspace(0,3,17)
phi = np.exp(-t*t/2)
w = 3/8*phi
w[[0,-1]] /= 2
beta = w @ (t*phi)**2


def score(y):
    u = y[...,None]*t
    return len(y)*(((np.cos(u).mean(0)-phi)**2+np.sin(u).mean(0)**2) @ w)


def sig(x,a):
    u = (x @ a.T).unsqueeze(-1)*x.new_tensor(t)
    return x.shape[-2]*(((u.cos().mean(-3)-x.new_tensor(phi)).square()
                         +u.sin().mean(-3).square()) @ x.new_tensor(w)).mean()


def sadl(a, excitation=False):
    mode = 'reference_excitation_only_free_energy' if excitation else 'reference_excitation_free_energy'
    return CanonicalCapacityMatching(lambda z: sig(z,a), output_weight=.03,
             bridge_weight=.01, mode=mode, demand_alpha=.5, ridge=.001, snr=9.)
