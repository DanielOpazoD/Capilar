"""Comparar correcciones temporales en desarrollo sin consultar 167 ni los exámenes."""

import json

import numpy as np
from riesgo303 import GROUPS
from senales301 import CACHE, ROOT, development


def data():
    a, hands, _ = development()
    with np.load(CACHE / "dev.npz") as f:
        e = dict(f)
    with np.load(CACHE / "oof.npz") as f:
        r = dict(f)
    return a, e, r, hands


def metrics(y, t, mask):
    good = mask & np.isfinite(y)
    err = abs(y[good] - t[good])
    return {
        "n": int(good.sum()),
        "fp": int((mask & ~good).sum()),
        "hit": int((err < 0.5).sum()),
        "large": int((err >= 1).sum()),
        "bias": float(np.mean(t[good] - y[good])) if len(err) else None,
        "mae": float(err.mean()) if len(err) else None,
    }


def adjustments(a, e, r):
    t = a["t"]
    bias = r["bias"]
    clock = e["date"] - t
    other = r["lateBias"] + clock
    return {
        "referencia": np.zeros(len(t)),
        "aprendida": bias,
        "fecha": clock,
        "corregida": other,
        "mixta": 0.5 * (bias + other),
        "promedio": 0.5 * (bias + clock),
    }


def study(a, e, r):
    out = {}
    t = a["t"]
    dev = np.isin(a["g"], GROUPS)
    old = a["admitted"]
    for name, delta in adjustments(a, e, r).items():
        for alpha in (0.25, 0.5, 0.75, 1.0):
            if name == "referencia" and alpha != 1.0:
                continue
            mask = (t >= 5.5) & (t < 8)
            times = t + np.where(mask, alpha * delta.clip(-0.48, 0.48), 0.0)
            out[f"{name}_{alpha}"] = {
                str(g): metrics(a["target"], times, old & mask & (a["g"] == g))
                for g in GROUPS
            }
            out[f"{name}_{alpha}"]["all"] = metrics(
                a["target"], times, old & mask & dev
            )
    return out


if __name__ == "__main__":
    a, e, r, _ = data()
    out = study(a, e, r)
    (ROOT / "Variantes303.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    for k, v in out.items():
        print(
            k,
            v["all"]["hit"],
            round(v["all"]["mae"], 4),
            [round(v[str(g)]["mae"], 4) for g in GROUPS],
        )
