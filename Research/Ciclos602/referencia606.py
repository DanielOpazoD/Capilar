"""Reconstruir el competidor de alta especificidad en los mismos cuadros."""

import sys

import numpy as np
from contraste600 import extra

from datos602 import WORK
from extraer602 import paths

if __name__ == "__main__":
    for name in sys.argv[1:]:
        v = []
        for path in paths(name):
            n = path.stem[3:]
            x = np.load(path.with_name("signal" + n + ".npy"))[:, :, :32]
            v.append(extra(x, None))
        np.save(WORK / (name + "_600r.npy"), np.concatenate(v))
        print(name, len(v), flush=True)
