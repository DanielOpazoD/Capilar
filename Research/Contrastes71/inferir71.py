"""Cómputo de las tres lecturas sin etiquetas. Se reciben únicamente características observables."""

import json

import numpy as np
import torch
from capas66 import sha

from banco71 import HERE
from espectro71 import signal as chromatic
from red71 import Net


def load(device="cpu", folder=HERE):
    meta = json.loads((folder / "Entrenamiento.json").read_text())
    models = []
    for i, row in enumerate(meta):
        p = folder / f"pesos/color{i}.npz"
        if sha(p) != row["sha256"] or sha(HERE / "red71.py") != row["model"] or i != row["index"]:
            raise ValueError("Los pesos y el modelo no coinciden.")
        net = Net(i)
        with np.load(p, allow_pickle=False) as f:
            net.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()}, strict=True)
        models.append(net.to(device).eval())
    if len(models) != 3:
        raise ValueError("Falta un modelo.")
    return models


@torch.inference_mode()
def predict(nets, x):
    if x.shape[1:] != (38, 13, 24) or not np.isfinite(x).all():
        raise ValueError("Sensores incompatibles")
    device = next(nets[0].parameters()).device
    data = torch.from_numpy(np.ascontiguousarray(x, dtype="f")).to(device)
    outputs = [net(data) for net in nets]
    z, d, g, t, curve, _, amp, cf, tw, minima = [
        torch.stack(v, 1).cpu().numpy().astype(float) for v in zip(*outputs, strict=True)
    ]
    camera = cf.mean(1)
    dalt = tw.mean(1)
    observed = x[..., 1].astype(float).mean(2)
    rows = []
    for i, v in enumerate(x.astype(float)):
        c = camera[i]
        raw = observed[i]
        distances = np.abs(c[-6:] - raw[-6:, None]).mean(0)
        core, halo, shaft, prior = v[..., :3], v[..., 3:6], v[..., 6:9], v[..., 9:12]

        def gray(b):
            return b[..., 1] - b[..., 0]

        # Cuatro testigos que no dependen de la salida del modelo.
        signal = np.stack(
            (gray(core) - gray(shaft), gray(core) - gray(halo), gray(prior) - gray(shaft), v[..., 18]),
            -1,
        )
        tail = signal[-4:].mean(0)
        peak = signal[:5].mean(0)
        quality = v[:, :, 15]
        item = dict(
            spectrum=chromatic(v),
            z=z[i].tolist(),
            d=d[i].tolist(),
            g=g[i].tolist(),
            t=t[i].tolist(),
            m=minima[i].tolist(),
            size=amp[i].tolist(),
            trajectory=(8 * curve[i, :, :, 1].mean(0)).tolist(),
            deficit=(0.25 * curve[i, :, :, 0].mean(0)).tolist(),
            measured=raw.tolist(),
            camera=c.tolist(),
            alternatives=dalt[i].tolist(),
            distance=distances.tolist(),
            first=peak.mean(0).tolist(),
            last=tail.mean(0).tolist(),
            endRegions=(tail < 0).sum(0).tolist(),
            changeRegions=(tail < peak).sum(0).tolist(),
            quality=float(quality.mean()),
            movement=float((v[:, :, 16] * quality).mean()),
            relief=float(v[:, :, 17].mean()),
            adjust=float(np.abs(gray(prior) - gray(core)).mean()),
        )
        if not all(np.isfinite(np.asarray(a)).all() for k, a in item.items() if k != "spectrum"):
            raise ValueError("Predicción no finita")
        rows.append(item)
    return rows
