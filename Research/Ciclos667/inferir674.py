"""Inferencia individual de los mapas y del reloj, sin etiquetas ni calibración."""

import json
from pathlib import Path

import numpy as np
import torch

from arbol674 import correct
from red669 import Clock, maps

HERE = Path(__file__).resolve().parent


def weights(folder):
    nets = []
    for i in range(4):
        net = Clock(bool(i % 2)).eval()
        with np.load(folder / f"color{i}.npz", allow_pickle=False) as data:
            net.load_state_dict(
                {key: torch.from_numpy(data[key]) for key in data.files}
            )
        nets.append(net.to("mps" if torch.backends.mps.is_available() else "cpu"))
    return nets


def point(p):
    # Mediana condicional del tiempo y masa local incondicional. No se
    # redistribuye hacia antes de 8 s la masa de los intervalos posteriores.
    mass = p[:, :80].astype(np.float64)
    total = mass.sum(1)
    bins = (mass.cumsum(1) < total[:, None] * 0.5).sum(1)
    local = np.abs(np.arange(80)[None] - bins[:, None]) < 5
    return (bins + 1) / 10, (mass * local).sum(1)


@torch.inference_mode()
def infer(nets, z, q, pos):
    x = maps(*(torch.as_tensor(v) for v in (z, q, pos)))
    x = x.to(next(nets[0].parameters()).device)
    raw = [net(x) for net in nets]
    density = np.stack([v[0].softmax(1).cpu().numpy() for v in raw])
    if not np.isfinite(density).all():
        raise ValueError("Salida no finita")
    source = np.mean([raw[i][1].cpu().numpy()[:, :, 0] for i in (1, 3)], axis=0)
    a, b = density[::2].mean(0), density[1::2].mean(0)
    points = [point(p) for p in (a, b, (a + b) * 0.5)]
    return source, np.array(points).transpose(2, 0, 1)


def setup():
    spec = json.loads((HERE / "Reloj674.json").read_bytes())
    with np.load(HERE / "Bosque674.npz", allow_pickle=False) as d:
        params = {k: d[k] for k in d.files}
    return weights(HERE / "nube/pesos"), spec, params


def predict(runtime, z, q, pos, old):
    nets, card, params = runtime
    ix = np.flatnonzero(np.isfinite(old))
    new = old.copy()
    if len(ix):
        _, p = infer(nets, z[ix], q[ix], pos[ix])
        new[ix] = correct(old[ix], p, card, params)
    if not np.array_equal(np.isfinite(old), np.isfinite(new)):
        raise ValueError("Cambió una decisión de admisión")
    if np.any((new[ix] <= 0) | (new[ix] > 8) | (abs(new[ix] - old[ix]) > 0.250001)):
        raise ValueError("Corrección fuera de rango")
    return new
