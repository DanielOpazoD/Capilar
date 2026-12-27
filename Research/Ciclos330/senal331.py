"""Estimar T90, cruce, calidad y evidencia terminal sin etiquetas ni identificadores."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

from train330 import Net

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build/ciclos330"
INPUT = (
    "profile",
    "available",
    "t",
    "late",
    "width",
    "oldlow",
    "low",
    "stop",
    "admitted",
    "geom",
    "start",
    "veto",
)
OBS = (
    "p",
    "floor",
    "pmax",
    "lateP",
    "lateMin",
    "clock",
    "sd",
    "q90",
    "quality",
    "confidence",
    "risk8",
    "riskMax",
    "riskMin",
    "shortfall",
    "upper",
    "baseNet",
    "density",
    "ordinal",
    "hard",
    "hardMin",
    "diffuse",
    "sign",
    "trend",
)
EVIDENCE = (
    "available",
    "t",
    "late",
    "width",
    "oldlow",
    "low",
    "stop",
    "admitted",
    "geom",
    "start",
    "veto",
)


def optical(a):
    # Lista explícita para que ni la mano ni el tipo de archivo sean predictores.
    return {k: a[k] for k in INPUT}


@lru_cache(maxsize=8)
def network(i):
    m = Net(i // 2)
    with np.load(ROOT / f"nube/pesos/color{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f.files})
    return m.eval()


@torch.inference_mode()
def predict(x):
    if not len(x) or x.shape[1:] != (38, 92) or not np.isfinite(x).all():
        raise ValueError("Perfil óptico inválido")
    torch.set_num_threads(1)
    batches = []
    for j in range(0, len(x), 64):
        z = torch.as_tensor(np.ascontiguousarray(x[j : j + 64]), dtype=torch.float32)
        views = []
        for i in range(8):
            p, t, r, _, h, _, _, confidence, ending, quality = network(i)(z)
            hit, bound, scale = quality.unbind(-1)
            views.append(
                torch.stack(
                    (
                        p.sigmoid(),
                        t,
                        r[:, -4:].amax(1),
                        confidence.sigmoid(),
                        ending.sigmoid(),
                        hit.sigmoid(),
                        bound.sigmoid(),
                        torch.nn.functional.softplus(scale),
                        t + h,
                    ),
                    dim=1,
                )
            )
        batches.append(torch.stack(views, dim=1).numpy().astype(float))
    result = np.concatenate(batches)
    if not np.isfinite(result).all():
        raise ValueError("Predicción no finita")
    return result


def signals(x):
    if not len(x):
        return {k: np.zeros(0) for k in OBS}
    pred = predict(x)
    p, t, r, c, l, h, b, q, u = np.moveaxis(pred[:, 2:], 2, 0)
    # Contraste de densidad roja-verde relativo a la segunda referencia. Se retiene el
    # desacuerdo espacial en las últimas tres ventanas y el signo de la pendiente.
    tissue = x[:, :, 14:66].reshape(len(x), 38, 13, 4)
    rg = tissue[:, :, :, 0] - tissue[:, :, :, 1] - (x[:, :, 7] - x[:, :, 8])[:, :, None]
    early = np.median(rg[:, :3], axis=1)
    end = np.median(rg[:, -3:], axis=1)
    d = end - early
    delta = end - np.median(rg[:, -9:-6], axis=1)
    out = {
        "p": p.mean(1),
        "floor": p.min(1),
        "pmax": p.max(1),
        "lateP": l.mean(1),
        "lateMin": l.min(1),
        "clock": np.median(t, axis=1),
        "sd": t.std(1),
        "q90": q.mean(1),
        "quality": h.mean(1),
        "confidence": c.mean(1),
        "risk8": b.mean(1),
        "riskMax": b.max(1),
        "riskMin": b.min(1),
        "shortfall": np.quantile(r, 0.8, axis=1),
        "upper": np.median(u, 1),
    }
    for j, key in enumerate(("baseNet", "density", "ordinal", "hard")):
        out[key] = pred[:, 2 * j : 2 * j + 2, 1].mean(1)
    out["hardMin"] = p[:, -2:].min(1)
    out["diffuse"] = np.median(abs(d - np.median(d, axis=1, keepdims=True)), axis=1)
    out["sign"] = np.mean(d > 0, axis=1)
    out["trend"] = np.median(delta, axis=1)
    assert tuple(out) == OBS
    return out


def evidence(a):
    if set(a) != set(INPUT):
        raise ValueError("El lector requiere solo observaciones ópticas y temporales")
    x = a["profile"]
    n = len(x)
    if (
        x.shape != (n, 38, 92)
        or any(len(z) != n or not np.isfinite(z).all() for z in a.values())
        or (a["start"] < 0).any()
    ):
        raise ValueError("Medidas de entrada inválidas")
    z = {k: a[k].copy() for k in EVIDENCE}
    # Ninguna decisión de admisión previa es necesaria para evaluar toda la geometría apta.
    ids = np.flatnonzero(z["geom"])
    for k, v in signals(x[ids]).items():
        z[k] = np.zeros(n)
        z[k][ids] = v
    return z
