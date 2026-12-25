"""Métricas de tiempo y seguridad con agrupación por mano."""

import numpy as np
from optica538 import endpoint


def counts(m, k, v):
    y = np.array([r["T"] or 0.0 for r in m])
    end = np.array([endpoint(r, k) for r in m])
    t = np.array([a if a is not None else np.nan for a in v])
    ok = (y > 0) & (y <= end)
    num = np.isfinite(t)
    err = abs(t - y)
    hands = {r["seed"] for r, a in zip(m, num & ok) if a}
    return dict(
        n=len(m),
        visible=int(ok.sum()),
        reported=int((num & ok).sum()),
        correct=int((num & ok & (err < 0.5)).sum()),
        hands=len(hands),
        mae=float(np.mean(err[num & ok])) if np.any(num & ok) else None,
        controls=int((y == 0).sum()),
        fp=int((num & (y == 0)).sum()),
        truncated=int((y > end).sum()),
        premature=int((num & (y > end)).sum()),
    )


def report(m, k, outputs, previous=None):
    keys = list(outputs[0])
    result = {
        name: counts(m, k, [o[name] for o in outputs])
        for name in keys
        if name
        in (
            "538",
            "sensible",
            "red",
            "exponencial",
            "local",
            "relativa",
            "localAux",
            "relativaAux",
        )
    }
    if previous is not None:
        old = [r["t"] for r in previous]
        result["532"] = counts(m, k, old)
        result["extraErrors"] = sum(
            out["538"] is not None
            and v is None
            and not (r["T"] and r["T"] <= endpoint(r, k))
            for r, v, out in zip(m, old, outputs)
        )
    result["byCodec"] = {}
    for codec in (0, 18, 28):
        ids = [i for i, r in enumerate(m) if r["crf"] == codec]
        result["byCodec"][codec] = counts(
            [m[i] for i in ids], k, [outputs[i]["538"] for i in ids]
        )
    return result
