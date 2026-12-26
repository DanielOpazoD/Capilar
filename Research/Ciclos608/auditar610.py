"""Calcular indicadores de color después de sellar las predicciones de la red."""

import json
import os
import sys
from pathlib import Path

import numpy as np
import torch

from reconstruir610 import WORK, optics, restore

DEV = ("nueva", "otrasLuces", "copias", "swiftB")
FIT = ("principal", "dificil", "replica", "transferencia", "alterno", "swift")
PREV = WORK.parent / "ciclos602"


def experiment(name, root=None):
    if root is None:
        root = PREV if name in DEV + FIT else WORK
    folder = Path(root) / name
    batches = sorted(folder.glob("raw*.npz"))
    if not batches:
        raise FileNotFoundError(folder)
    data, errors, examples = [], [], []
    for path in batches:
        with np.load(path) as d:
            z, q, pos = [d[f] for f in ["z", "q", "pos"]]
        truth = path.with_name("clean" + path.stem[3:] + ".npy")
        need = name not in FIT and not name.startswith("swift")
        for j in range(0, len(z), 192):
            sel = slice(j, j + 192)
            f, out = restore(
                z[sel],
                q[sel],
                pos[sel],
                ablation=True,
                device=os.environ.get("CAPILAR_610", "cpu"),
            )
            data.append(f)
            # Solo para métricas, la referencia no se entrega al lector.
            if need:
                y = np.load(truth, mmap_mode="r")[sel]
                raw, plane = optics(z[sel])
                out.update(observado=raw, plano=plane)
                errors.append(
                    {k: np.abs(v - y).mean((1, 2, 3)) for k, v in out.items()}
                )
                examples.append(
                    {
                        k: -np.median(v[:, :, :, 0], axis=2)
                        for k, v in dict(out, ideal=y).items()
                        if k not in ("sinColor", "conColor")
                    }
                )
    for dest, table in [
        ("indicadores", data),
        ("errores", errors),
        ("trazas", examples),
    ]:
        if table:
            np.savez(
                WORK / f"{name}_{dest}.npz",
                **{k: np.concatenate([d[k] for d in table]) for k in table[0]},
            )
    print(name, sum(len(d["time"]) for d in data), flush=True)


def summary(names):
    result = {}
    for name in names:
        root = PREV if name in DEV + FIT else WORK
        rows = json.loads((root / f"{name}.json").read_text())
        with np.load(WORK / f"{name}_indicadores.npz") as f:
            y = np.array([r["verdad"] or 0 for r in rows])
            keep = (y > 0) & np.array([not r.get("fallo") for r in rows])
            clocks = {
                k: float(np.mean(np.abs(y[keep] - f[k][keep])))
                for k in ("ablacion0", "ablacion1", "time")
            }
        result[name] = {"relojSinFiltro": clocks, "color": {}}
        if name.startswith("swift"):
            continue
        cases = np.array([r["caso"] for r in rows])
        with np.load(WORK / f"{name}_errores.npz") as err:
            for k, mask in [
                ("todas", np.ones(len(y), bool)),
                ("llega", y > 0),
                ("mixta", cases == "mixta"),
                (
                    "optica",
                    np.isin(cases, ["copia", "sombra", "reflejo", "extendida", "giro"]),
                ),
                ("detenida", cases == "detenida"),
                ("pendiente", cases == "pendiente"),
            ]:
                result[name]["color"][k] = {
                    "n": int(mask.sum()),
                    **{u: float(err[u][mask].mean()) for u in err.files},
                }
    return result


if __name__ == "__main__":
    torch.set_num_threads(4)
    for name in sys.argv[1:] or DEV:
        experiment(name)
