"""Estimar T90, cruce, calidad y evidencia terminal sin etiquetas ni identificadores."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch

from train324 import Net

ROOT = Path(__file__).resolve().parent
BUILD = ROOT.parents[1] / "build/ciclos324"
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
    "lateP",
    "floor",
    "clock",
    "sd",
    "q90",
    "confidence",
    "quality",
    "risk8",
    "shortfall",
    "upper",
    "stopP",
    "stopLate",
    "lossP",
    "lossLate",
    "baseline",
    "direct",
    "end",
    "guard",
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


def interrupt(x, date):
    # Interrumpir la tendencia de cada zona respecto al testigo de falange, manteniendo
    # fluctuaciones rápidas y variación común. No modificar el prefijo ni los dos testigos.
    if len(date) != len(x) or not np.isfinite(date).all():
        raise ValueError("Fecha inválida")
    result = x.astype("f", copy=True)
    ref = result[:, :, 7:10, None].transpose(0, 1, 3, 2)
    rgb = result[:, :, 14:66].reshape(len(x), 38, 13, 4)[:, :, :, :3]
    y = rgb - ref
    pad = np.pad(y, ((0, 0), (2, 2), (0, 0), (0, 0)), mode="edge")
    smooth = sum(w * pad[:, i : i + 38] for i, w in enumerate((1, 2, 3, 2, 1))) / 9.0
    cut = np.floor((date - 1.0) * 4).clip(2, 35).astype(int)
    delta = smooth[np.arange(len(x)), cut][:, None] - smooth
    rgb += np.where((np.arange(38)[None, :] > cut[:, None])[:, :, None, None], delta, 0)
    return result


def signals(x):
    if not len(x):
        return {k: np.zeros(0) for k in OBS}
    pred = predict(x)
    p, t, r, c, l, h, b, q, u = np.moveaxis(pred[:, 2:], 2, 0)
    clock = np.median(t, 1)
    stop = predict(interrupt(x, clock))[:, 2:, :]
    out = {
        "p": p.mean(1),
        "lateP": l.mean(1),
        "floor": p.min(1),
        "clock": clock,
        "sd": t.std(1),
        "q90": q.mean(1),
        "confidence": c.mean(1),
        "quality": h.mean(1),
        "risk8": b.mean(1),
        "shortfall": np.quantile(r, 0.8, axis=1),
        "upper": np.median(u, 1),
        "stopP": stop[:, :, 0].mean(1),
        "stopLate": stop[:, :, 4].mean(1),
    }
    out.update(lossP=out["p"] - out["stopP"], lossLate=out["lateP"] - out["stopLate"])
    for j, key in enumerate(("baseline", "direct", "end", "guard")):
        out[key] = pred[:, 2 * j : 2 * j + 2, 1].mean(1)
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
