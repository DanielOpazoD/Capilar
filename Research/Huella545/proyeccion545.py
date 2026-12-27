"""Comprobación exploratoria posterior. Proyectar la malla densa a las 25 entradas del motor 544."""

import json
import joblib
import numpy as np
from extraer545 import WORK, SEEDS
from huella545 import support, probabilities
from malla545 import UV, C25
from congelado545 import clipped
from sellar544 import verify


def projector(name, pr):
    # Repartir la contribución de cada parche entre vecinas de la cuadrícula original.
    # El soporte permanece fijo, incluida la validez de la zona en el anclaje inicial.
    kernel = np.maximum(1 - abs(UV[C25, None] - UV[None, :]) / 0.28, 0)
    # Extender las celdas exteriores hasta los bordes de la región cubierta.
    if name == "huella":
        kernel = np.maximum(
            1 - abs(UV[C25, None] - UV[None, :].clip(-0.56, 0.56)) / 0.28, 0
        )
    w = kernel.prod(2) * support(name, pr)[None]
    good = w.sum(1) > 0.10
    w[~good] = 0.0
    w[np.flatnonzero(~good), C25[~good]] = 1
    return w / w.sum(1, keepdims=True), good


def remap(name, pr, raw, x):
    w, good = projector(name, pr)
    u = x.copy()
    n = len(raw)
    a = w @ raw
    u[:n, :75] = a[:, :, :3].reshape(n, 75)
    u[:n, 99:124] = a[:, :, 3] * good
    u[:n, 137:140] = a[:, :, :3].mean(1)
    u[n:] = 0.0
    return u


def evaluate():
    verify()
    model = joblib.load(WORK / "spatial.local")
    model.n_jobs = 1
    matrices = {"C81": [], "huella": []}
    meta = []
    for s in SEEDS["test"]:
        with np.load(WORK / f"data/{s}.npz") as z:
            p = probabilities(model, z["desc"])
            meta.extend(json.loads(str(z["meta"])))
            for x, row, raw in zip(z["x"], p, z["raw"]):
                for name in matrices:
                    matrices[name].append(remap(name, row, raw, x))
    for name, v in matrices.items():
        y = clipped(np.stack(v), meta)
        np.save(WORK / (name + ".npy"), y)
        print(name, len(y), flush=True)


if __name__ == "__main__":
    evaluate()
