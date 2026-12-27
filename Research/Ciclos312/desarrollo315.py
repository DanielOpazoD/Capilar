"""Inspección exclusivamente de desarrollo 149, 155 y 161. Reservar 167 para calibrar."""

import json

import numpy as np
from explorar303 import data, metrics
from regla309 import choose

from extraer314 import CACHE, init
from rutas317 import development_paths
from senal315 import evidence, features


def dev():
    a, w, r, h = data()
    with np.load(CACHE.parent / "ciclos306/dev.npz") as f:
        e = dict(f)
    old, t, scale, why, _steps = choose(a, e, w, r)
    path = CACHE / "sensores.json"
    if not path.exists():
        rows = evidence(a, development_paths(a, h))
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(rows, allow_nan=False))
        tmp.replace(path)
    else:
        rows = json.loads(path.read_text())
    obs = features(rows)
    return a, e, w, r, h, obs, old, t, scale, why


def explore():
    a, _e, _w, _r, _h, s, old, t, _scale, why = dev()
    d = np.isin(a["g"], [149, 155, 161])
    y = a["target"]
    base = a["admitted"]
    print("244", metrics(y, t, d & base), "310", metrics(y, t, d & old))
    additions = (why == "adicional") & d
    print("altas", metrics(y, t, additions))
    for name, mask in [("previas", base), ("adicional", additions), ("soporte", ~base)]:
        z = d & mask & s["ok"]
        print(name, metrics(y, t, z))
        for key in [
            "prob",
            "minP",
            "confidence",
            "weak",
            "jitter",
            "spanT",
            "spread",
            "bound",
            "tail",
            "progress",
            "shaft",
            "post",
            "loop",
            "apart",
            "drift",
        ]:
            print(key, np.round(np.quantile(s[key][z], [0, 0.1, 0.5, 0.9, 1]), 3))
        for key in ["originalT", "newT", "clock"]:
            for alpha in (0.20, 0.45, 1.0):
                updated = t + alpha * (s[key] - t).clip(-0.5, 0.5)
                print(key, alpha, metrics(y, updated, z))
    for j in np.flatnonzero(additions):
        print(
            j,
            round(t[j], 3),
            round(y[j], 3),
            *[
                round(s[k][j], 3)
                for k in [
                    "minP",
                    "confidence",
                    "weak",
                    "spanT",
                    "bound",
                    "progress",
                    "shaft",
                    "clock",
                    "drift",
                ]
            ],
        )


if __name__ == "__main__":
    init()
    explore()
