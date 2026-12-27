"""Fallo de referencia cuando el video comienza en contacto. Diagnóstico separado del veto."""

import numpy as np
import torch

from banco66 import seeds
from capas66 import ROOT, save
from inferir66 import infer, load
from oraculo66 import target_maps


def risk(operator):
    # En los dos primeros instantes, al menos 2 % de la vista reconocida como operador.
    return ((operator[:, :2] >= 0.5).mean(axis=(-1, -2)) >= 0.02).all(1)


def compare(name):
    values = []
    for i in seeds(name):
        with np.load(ROOT / name / f"{i}.npz", allow_pickle=False) as z:
            # Una trayectoria rápida por mano para evitar duplicar la misma presión.
            t = z["g"][0, :, 1]
            x = z["rgb"][0]
            y = target_maps(z["y"][0])[:, 1]
            j = np.flatnonzero(t >= -1.20)[0]
            values.append((x[:2], x[j : j + 12], y[j : j + 12], t[j : j + 12], i, j))
    models = [load(k) for k in range(3)]
    total = 0
    reject = 0
    miss = 0
    counts = np.zeros((3, 2, 3))
    for start in range(0, len(values), 16):
        valid, x, y, t, ids, offsets = zip(*values[start : start + 16])
        doubled = np.concatenate([np.stack(x), np.tile(np.stack(valid), (1, 6, 1, 1, 1))])
        static = infer(models[0], doubled)[0][:, :, 1]
        n = len(ids)
        total += n
        reject += int(risk(static[n:]).sum())
        miss += int((~risk(static[:n])).sum())
        truncated = sum(infer(m, np.stack(x))[0][:, :, 1] for m in models[1:]) * 0.5
        intact = []
        for idx, j in zip(ids, offsets):
            with np.load(ROOT / "pred" / f"{idx}.npz", allow_pickle=False) as pred:
                intact.append(sum(pred[f"m{z}"][0, j : j + 12, 1].astype("f") for z in (1, 2)) / 510.0)
        for k, a in enumerate((np.stack(intact), truncated, static[:n])):
            for u, sel in enumerate((np.stack(t) < 0, np.stack(t) >= 0.5)):
                true = np.stack(y)[sel] >= 0.5
                out = a[sel] >= 0.5
                counts[k, u] += [(out & true).sum(), out.sum(), true.sum()]
    r = dict(hands=total, missed=miss, falseWarnings=reject)
    for k, v in zip(("full", "cropped", "static"), counts):
        assert v[1, 2] == 0
        r[k] = dict(pressedDice=float(2 * v[0, 0] / (v[0, 1] + v[0, 2])), pixelsAfter=int(v[1, 1]))
    print(name, r, flush=True)
    return r


if __name__ == "__main__":
    torch.set_num_threads(3)
    result = {k: compare(k) for k in ("ajuste", "examen", "camara")}
    save(ROOT / "Inicio.json", result)
