"""Cómputo de las tres lecturas sin etiquetas. Se reciben únicamente características observables."""

import json

import numpy as np
import torch
from capas66 import sha

from banco70 import HERE
from red70 import Net


def load(device="cpu", folder=HERE):
    meta = json.loads((folder / "Entrenamiento.json").read_text())
    models = []
    for i, row in enumerate(meta):
        p = folder / f"pesos/color{i}.npz"
        if sha(p) != row["sha256"] or sha(HERE / "red70.py") != row["model"] or i != row["index"]:
            raise ValueError("Los pesos y el modelo no coinciden.")
        net = Net(i)
        with np.load(p, allow_pickle=False) as f:
            net.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()}, strict=True)
        models.append(net.to(device).eval())
    if len(models) != 3:
        raise ValueError("Falta un modelo.")
    return models


@torch.inference_mode()
def predict(nets, obs):
    device = next(nets[0].parameters()).device
    inputs = [
        torch.from_numpy(np.ascontiguousarray(obs[k], dtype="f")).to(device)
        for k in ("rgb", "ref", "clean", "vis")
    ]
    if not all(torch.isfinite(x).all() for x in inputs):
        raise ValueError("Entrada no finita.")
    outputs = [net(*inputs) for net in nets]
    z, d, g, t, curve, local, amplitude = [
        torch.stack(v, 1).cpu().numpy().astype(float) for v in zip(*outputs, strict=True)
    ]
    y = detectors(obs)
    readings = []
    for i, check in enumerate(y):
        item = dict(
            z=z[i].tolist(),
            d=d[i].tolist(),
            g=g[i].tolist(),
            t=t[i].tolist(),
            size=amplitude[i].tolist(),
            sample=check,
            trajectory=(8 * curve[i, :, :, 1].mean(0)).tolist(),
        )
        if not all(np.isfinite(np.asarray(v)).all() for k, v in item.items() if k != "sample"):
            raise ValueError("Predicción no finita")
        readings.append(item)
    return readings


def detectors(obs):
    """Testigo independiente, sin el reloj ni predicciones del nuevo modelo."""
    x = obs["rgb"].astype(float)
    r = obs["ref"][:, None].astype(float)

    def density(x):
        x = x / 255
        y = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
        optical_log = np.log(np.maximum(y, 0.001))
        return 100 * (optical_log[..., 1] - optical_log[..., 0])

    green = (x - r)[:, :, :13, 1]
    c = density(x) - density(r)
    shaft = c[:, :, 21:36].mean(2)
    corr = c[:, :, :13] - shaft[:, :, None]
    p = np.stack([green, c[:, :, :13], corr, obs["clean"][:, :, :13, 1]], -1)
    a = p[:, 1:5].mean(1)
    b = p[:, -3:].mean(1)
    q = p.mean(2)
    # Dispersión de diferencias sucesivas para no confundir una pendiente con ruido.
    e = np.diff(q[:, -10:], axis=1)
    mad = 1.4826 * np.median(np.abs(e - np.median(e, axis=1, keepdims=True)), axis=1) / np.sqrt(2)
    return [
        dict(
            first=i.mean(0).tolist(),
            end=j.mean(0).tolist(),
            noise=k.tolist(),
            regions=(i > j).sum(0).tolist(),
            greenSD=float(j[:, 0].std()),
            tail=(z[-10:-5].mean(0) - z[-3:].mean(0)).tolist(),
        )
        for i, j, k, z in zip(a, b, mad, q, strict=True)
    ]
