"""Decisión experimental sobre una sola toma. Las etiquetas se usan solo en develop."""

import json

import numpy as np
import torch
from luz295 import describe, guard
from plano296 import signature
from red297 import ROOT, predict
from regla250 import allowed, measures
from regla291 import calibrate


def preselect(a):
    return allowed(a, measures(a)) & (a["late"] > 0.8) & (a["t"] >= 5.85)


def evidence(a, raw):
    torch.set_num_threads(1)
    prior = a["admitted"].astype(bool)
    candidate = preselect(a)
    n = len(prior)
    ix = np.flatnonzero(prior | candidate)
    if len(ix) == 0:
        return None
    stats = describe(raw[ix])
    ev = {"drift": guard(stats), "witness": stats[:, :, 0]}
    spatial = signature(a["profile"][ix])
    ev.update(spatial)
    neural = predict(a["profile"][ix])
    ev.update(neural)
    out = {}
    for k, z in ev.items():
        if not np.isfinite(z).all():
            raise ValueError("Evidencia no finita")
        v = np.zeros((n,) + z.shape[1:], dtype=z.dtype)
        v[ix] = z
        out[k] = v
    return out


def decide(a, e):
    prior = a["admitted"].astype(bool)
    t = a["t"].astype(float)
    candidate = preselect(a)
    stages = {"previa": prior, "propuestas": candidate}
    spatial = (e["count"] >= 4) & (e["fall"] > 0.06) & (e["strength"] > 0.10)
    signal = candidate & spatial & (a["rg"][:, 0] < 0.24)
    stable = (
        signal
        & (e["confidence"] > 0.95)
        & (e["probed"] > 0.95)
        & (e["sensitivity"] < 0.20)
    )
    consistent = (
        stable & (abs(e["date"] - t) < 0.40) & (e["sd"] < 0.32) & (e["tail"] < 0.085)
    )
    before = consistent & (np.maximum(e["date"], t) + e["width"] < 8.0)
    ok = before & (a["width"] < 0.30)
    stages.update(
        espacial=signal,
        estable=stable,
        concordante=consistent,
        frontera=before,
        estrecha=ok,
    )
    add = ok & ~e["drift"]
    keep = (prior | add) & ~e["drift"]
    stages.update(altas=add, bajas=prior & ~keep, final=keep)
    # La fecha previa se conserva para las mediciones comunes.
    date = np.where(add, 0.75 * t + 0.25 * e["date"], t)
    scale = np.where(
        date >= 5.75, np.clip(0.5 * (a["width"] + e["width"]), 0.22, 0.60), 1.0
    )
    why = np.select(
        [e["drift"], prior, add, consistent, stable, signal, candidate],
        [
            "deriva",
            "previa",
            "adicional",
            "frontera",
            "desacuerdo",
            "inestabilidad",
            "espacial",
        ],
        default="otros controles",
    )
    return keep, date, scale, why, stages


def develop():
    import pickle

    from reticula264 import raw
    from rutas282 import T

    with (T / "dev.pkl").open("rb") as f:
        m, _, _, _, _, hands = pickle.load(f)
    a = m["a"]
    y = a["target"]
    dev = a["g"] != 167
    path = T.parent / "ciclos294/dev.npz"
    e = evidence(a, raw("dev"))
    np.savez(path, **e)
    keep, date, scale, _why, stages = decide(a, e)
    late = date >= 5.75
    valid = keep & np.isfinite(y) & ~dev
    calibration = {
        name: calibrate(date, y, scale, hands, valid & group)
        for name, group in [("late", late), ("other", ~late)]
    }
    summary = {}
    for key, use in stages.items():
        mask = use & dev
        err = abs(date[mask] - y[mask])
        summary[key] = {
            "count": int(mask.sum()),
            "hands": len(np.unique(hands[mask])),
            "hit": int((err < 0.5).sum()),
            "mae": float(np.nanmean(err)) if np.isfinite(err).any() else None,
            "fp": int((~np.isfinite(err)).sum()),
            "large": int((err >= 1).sum()),
        }
    data = {"stages": summary, "calibration": calibration}
    (ROOT / "Desarrollo298.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )
    print(data)


if __name__ == "__main__":
    develop()
