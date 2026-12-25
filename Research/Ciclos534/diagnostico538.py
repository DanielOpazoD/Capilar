"""Relojes emparejados en prefijos. Rutas de desarrollo, sin usar el examen final."""

import numpy as np
from optica538 import score, matrix, WINDOWS, length
from rutas538 import WORK


def pack(x, m, source=None):
    from inferir537 import predict

    p = predict(x) if source is None else source
    v = matrix(x, m)
    f = score(v.reshape(-1, 66)).reshape(v.shape[:2])
    inputs = []
    for j, k in enumerate(WINDOWS):
        a = []
        for i, r in enumerate(m):
            n = length(x[i], r, k)
            a.append(
                np.r_[
                    v[j, i],
                    f[j, i],
                    p[i, :, max(0, n - 1)].flatten(),
                    p[i, :, max(0, n - 7)].flatten(),
                    p[i, :, max(0, n - 13)].flatten(),
                    x[i, max(0, n - 1), 140],
                    r["quality"],
                    r["onset"],
                ]
            )
        inputs.append(np.stack(a))
    return np.stack(inputs)


if __name__ == "__main__":
    from datos536 import read_groups
    import json

    x, m = read_groups(["dev", "d1", "d2", "d3"])
    a = pack(x, m)
    np.savez_compressed(WORK / "dev.npz", a=a, meta=json.dumps(m))
