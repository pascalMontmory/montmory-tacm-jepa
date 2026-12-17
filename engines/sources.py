import os, subprocess, sys, tempfile, ctypes
from pathlib import Path
import numpy as np
from scipy.special import ndtri

root = Path(os.getenv("TJ_SRC", ".external")).resolve()
repo = root / "montmory-prng-research"
ref = repo / "src/reference"
sys.path.extend(map(str, [ref, repo/"studies/jax-port-2026-10-21/montmory-jax-check",
                          root/"lejepa", root/"SADL/src/model/collapse_study"]))


def compile_c():
    with tempfile.TemporaryDirectory() as tmp:
        path = tmp + "/draw.so"
        subprocess.run(["cc", "-O3", "-shared", "-fPIC", "-I", str(ref),
                        "engines/draw.c", "-o", path], check=True)
        draw = ctypes.CDLL(path).draw
        draw.argtypes = [ctypes.c_uint64, ctypes.c_int, ctypes.c_void_p]
        draw.restype = None
        return draw


def normal(seed, k, d):
    x = np.empty((k,d))
    draw(seed, x.size, x.ctypes.data)
    return ndtri(x.clip(2**-54, 1-2**-53))


draw = compile_c()
