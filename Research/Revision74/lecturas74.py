"""Puntuaciones por video. El cálculo de las redes no tiene acceso al simulador ni a otros casos."""

import os
import sys
import time

import inferir72
import numpy as np
import torch
from capas66 import sha
from inferir73 import challenge
from preparar73 import BANKS

from banco74 import HERE, HOME
from base74 import DEV, path
from inferir74 import load, predict


def output(group, name):
    out = HOME / "salidas"
    out.mkdir(exist_ok=True)
    return out / f"{group}-{name}.npz"


def identify(xs, models, old):
    # Una forma constante evita recompilar el grafo para cada tamaño de lote en Apple Silicon.
    def fixed(x):
        if next(models[0].parameters()).device.type == "mps" and 0 < len(x) < 96:
            return np.pad(x, ((0, 96 - len(x)), (0, 0), (0, 0), (0, 0)), mode="edge")
        return x

    expanded = fixed(xs)
    a, c = predict(models, expanded, trace=True)
    a, c = a[: len(xs)], c[: len(xs)]
    y = inferir72.predict(old, expanded)[: len(xs)]
    q = np.asarray([i["z"] for i in y])
    v = 0.75 * q.mean(1) + 0.25 * q.min(1)
    # Analizar sensibilidad solo para las señales que podrían proponer una nueva cifra.
    keep = (np.median(a[:, :, 0], 1) > 0) & (v.min(1) > -0.5)
    stressed = np.full_like(a, -10.0)
    if np.any(keep):
        stressed[keep] = predict(models, fixed(challenge(xs[keep])))[: sum(keep)]
    return dict(current=a, progress=c, spectrum=v, stress=stressed)


def run(group, name, models, old):
    src = path(group, name).with_suffix(".npz")
    target = output(group, name)
    if target.exists():
        return
    tic = time.monotonic()
    with np.load(src, allow_pickle=False) as f:
        keys, xs = f["keys"], f["x"]
    n = int(os.getenv("N_BATCH", "96"))
    pieces = [identify(xs[j : j + n], models, old) for j in range(0, len(xs), n)]
    values = (
        {}
        if not pieces
        else {k: np.concatenate([a[k] for a in pieces]) for k in pieces[0]}
    )
    np.savez(
        target,
        keys=keys,
        src=sha(src),
        weights=sha(HERE / "Entrenamiento.json"),
        **values,
    )
    print(group, name, len(keys), round(time.monotonic() - tic, 2), flush=True)


def main():
    torch.set_num_threads(int(os.getenv("TORCH_THREADS", "4")))
    device = os.getenv(
        "DEVICE74", "mps" if torch.backends.mps.is_available() else "cpu"
    )
    models, old = [m.to(device) for m in load()], inferir72.load(device)
    for group in sys.argv[1:]:
        if group not in DEV:
            from politica74 import check

            check()
        for name in BANKS[group][1]:
            dest = path(group, name)
            for _ in range(600):
                if dest.exists() and dest.stat().st_size > 0:
                    break
                time.sleep(5)
            run(group, name, models, old)


if __name__ == "__main__":
    main()
