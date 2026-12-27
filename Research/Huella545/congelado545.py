"""Comparar la sustitución de las 25 posiciones sin ajustar el reloj de 544."""

import json
import numpy as np
from extraer545 import WORK, SEEDS
from malla545 import A25
from decision544 import choose
from lector544 import cuts
from sellar544 import verify
from inferir543 import predict
from lector538 import single


def clipped(x, m):
    # Solo la primera ventana de 544, porque los MP4 ya están recortados.
    # El lector largo nunca se aplica a estos videos.
    y = predict(x)
    thresholds = cuts()
    times = []
    for a, r, p in zip(x, m, y):
        n = np.flatnonzero(a[:, 140] > 0)
        if len(n) < 19 or a[n[-1], 140] > 3.7 or np.any(a[: n[-1] + 1, 140] <= 0):
            times.append(np.nan)
            continue
        h = n[-1] + 1
        v = single(a[:h], r, p[:, :, :4])
        row = np.r_[
            v,
            p[2:, h - 10 : h, 4].mean(),
            r["confidence"],
            r["second"],
            r["veto"],
            (a[7:h, 99:124].min(0) > 0.35).mean(),
            a[:h, 145].mean(),
            a[0, 143],
        ]
        times.append(choose(row, thresholds)[0])
    return np.array(times)


def get(seed):
    with np.load(WORK / f"data/{seed}.npz") as z:
        m = json.loads(str(z["meta"]))
        x = z["x"]
        u = x.copy()
        a = z["raw"][:, :, A25]
        n = a.shape[1]
        u[:, :n, :75] = a[:, :, :, :3].reshape(len(x), n, -1)
        u[:, :n, 99:124] = a[:, :, :, 3]
        u[:, :n, 137:140] = a[:, :, :, :3].mean(2)
        # Las covariables de calidad de anclaje (incluida la 145) quedan idénticas.
        # Ante inicio espurio temprano, no mezclar soportes.
        u[:, n:] = 0
    return m, x, u


if __name__ == "__main__":
    verify()
    xm = []
    xx = []
    xu = []
    for seed in SEEDS["test"]:
        m, x, u = get(seed)
        xm.extend(m)
        xx.append(x)
        xu.append(u)
    for name, buf in [("original", xx), ("amplia", xu)]:
        y = clipped(np.vstack(buf), xm)
        np.save(WORK / (name + ".npy"), y)
        print(name, len(y), flush=True)
