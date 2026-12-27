"""Pruebas de sensibilidad sobre señales, sin volver a generar los píxeles."""

import json
import numpy as np
from politica532 import run


def stress(path):
    with np.load(path) as f:
        x, ref, meta = f["x"], f["ref"], json.loads(str(f["meta"]))
    info = [dict(quality=r["quality"]) for r in meta]
    result = {}
    for k in ("flicker", "weak", "trim", "neutral"):
        y = x.copy()
        bgr = y[:, :, :39].reshape(len(y), 19, 13, 3)
        if k == "flicker":
            bgr *= 1 + 0.08 * np.cos(np.arange(19) * np.pi)[None, :, None, None]
        if k == "weak":
            bgr[:, :, :9] = 0.6 * bgr[:, :, :9] + 0.4 * bgr[:, 2:3, :9]
        if k == "trim":
            for a in y:
                a[max(0, int(a[:, -1].sum()) - 2) :] = 0
        if k == "neutral":
            bgr[:, :, :9] = bgr[:, 2:3, :9] * (
                (bgr[:, :, :9].mean(-1, keepdims=True) + 1)
                / (bgr[:, 2:3, :9].mean(-1, keepdims=True) + 1)
            )
        np.clip(bgr, 0, 255, out=bgr)
        out = run(y, info, ref)
        result[k] = {}
        for method in ("primary", "backup"):
            ids = [i for i, r in enumerate(out) if r[method] is not None]
            result[k][method] = dict(
                num=len(ids),
                invalid=sum(
                    k == "neutral"
                    or not meta[i]["T"]
                    or meta[i]["T"] > meta[i]["available"] - (0.2 if k == "trim" else 0)
                    for i in ids
                ),
            )
    return result
