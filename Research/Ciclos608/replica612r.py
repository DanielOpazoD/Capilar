"""Comparar la revisión tras la alerta y comprobar su transferencia en nuevas familias."""

import json
import os
import sys

import numpy as np
import torch

from confirmar612 import CONFIRM
from decision611 import decide
from evaluar612 import stats, write
from generar612 import BANKS, WORK
from reconstruir610 import restore
from resistencia612 import EXTRA


def signals(name):
    path = WORK / f"{name}_indicadores.npz"
    if not path.exists():
        batches = []
        for raw in sorted((WORK / name).glob("raw*.npz")):
            with np.load(raw) as data:
                z, q, p = [data[k] for k in ("z", "q", "pos")]
            for i in range(0, len(z), 192):
                sel = slice(i, i + 192)
                f, _ = restore(
                    z[sel], q[sel], p[sel], device=os.environ.get("CAPILAR_610", "cpu")
                )
                batches.append(f)
        np.savez(
            path, **{k: np.concatenate([a[k] for a in batches]) for k in batches[0]}
        )
    with np.load(path) as f:
        return dict(f)


def apply(name, mode):
    f = signals(name)
    with np.load(WORK / f"{name}_607.npz") as a:
        d = decide(a["t"], a["score"], a["valid"], f, mode)
        b = a["d"]
    return d, b


def run():
    torch.set_num_threads(3)
    retro = {}
    for key in list(BANKS) + list(EXTRA):
        d, b = apply(key, "612R")
        rows = json.loads((WORK / f"{key}.json").read_text())
        retro[key] = {"612R": stats(rows, d, b), "607": stats(rows, b, b)}
    (WORK / "Retrospectiva612R.json").write_text(
        json.dumps(retro, allow_nan=False, indent=2) + "\n"
    )
    for mode in ("612R", "612", "611S"):
        label = mode if mode == "612R" else mode + "confirm"
        for key in CONFIRM:
            d, b = apply(key, mode)
            np.save(WORK / f"{key}_{label}.npy", d)
        write(WORK, label, list(CONFIRM), plan=CONFIRM)


if __name__ == "__main__":
    if sys.argv[1:]:
        for name in sys.argv[1:]:
            signals(name)
    else:
        run()
