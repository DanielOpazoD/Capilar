"""Pruebas de sensibilidad de los relojes sobre perfiles de selección de 143."""

import json

import numpy as np
import torch
from red297 import AXIS, ROOT, estimate, perturb
from rutas282 import BUILD


def warp(x, k):
    position = ((AXIS / k - AXIS[0]) / 0.25).clip(0, len(AXIS) - 1)
    left = np.minimum(position.astype(int), len(AXIS) - 2)
    return x[:, left] + (x[:, left + 1] - x[:, left]) * (position - left)[None, :, None]


def study():
    torch.set_num_threads(1)
    with np.load(BUILD / "ciclos294/nube/banco294.npz") as data:
        x, y = data["verifica_x"], data["verifica_label"]
    valid = y[:, 0] > 0
    pos = np.flatnonzero(valid & (y[:, 1] >= 6) & (y[:, 1] < 8) & (y[:, 2] >= 0))
    stopped = y[pos, 2].astype(int)
    assert (y[stopped, 0] == 0).all()
    slow = x[pos]
    outputs = {}
    for name, source in [
        ("original", x),
        ("probe", perturb(slow)),
        ("fast", warp(slow, 0.8)),
        ("slow", warp(slow, 1.25)),
    ]:
        outputs[name] = np.concatenate(
            [estimate(source[i : i + 96], range(8)) for i in range(0, len(source), 96)]
        )
    tables = {}
    for j in range(5):
        group = slice(2 * j, 2 * j + 2) if j < 4 else slice(None)
        f = {k: r[:, group, :].mean(1) for k, r in outputs.items()}
        p, t = f["original"][:, :2].T
        both = np.stack([p[pos], p[stopped]], axis=1)
        base = t[pos]
        near = p[pos] > 0.95
        z = {
            "slow": len(pos),
            "controls": int((~valid).sum()),
            "over95": int(near.sum()),
            "controlsOver95": int((p[~valid] > 0.95).sum()),
            "pairedOrder": float((both[:, 0] > both[:, 1]).mean()),
            "mae": float(abs(base - y[pos, 1]).mean()),
            "probeShift": float(np.median(abs(f["probe"][:, 1] - base))),
        }
        for mode, factor in [("fast", 0.8), ("slow", 1.25)]:
            # Excluir objetivos fuera de la última ventana y separar pérdida de confianza.
            inside = y[pos, 1] * factor <= AXIS[-1]
            q = inside & near & (f[mode][:, 0] > 0.95)
            delta = f[mode][:, 1] - base
            z[mode] = {
                "inside": int(inside.sum()),
                "eligible": int((near & inside).sum()),
                "both": int(q.sum()),
                "follows": float((delta[q] * (factor - 1) > 0).mean())
                if q.any()
                else None,
                "shift": float(np.median(delta[q])) if q.any() else None,
                "expected": float(np.median(y[pos[q], 1] * (factor - 1)))
                if q.any()
                else None,
            }
        tables[str(j) if j < 4 else "all"] = z
    (ROOT / "Sensibilidad297.json").write_text(
        json.dumps(tables, indent=2, allow_nan=False) + "\n"
    )
    print(tables["all"])


if __name__ == "__main__":
    study()
