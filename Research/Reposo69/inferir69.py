"""Cómputo de las tres lecturas sin etiquetas. Se reciben únicamente características observables."""

import json

import numpy as np
import torch
from capas66 import sha

from banco69 import HERE
from cromatico69 import witness
from red69 import Net


def load(device="cpu", folder=HERE):
    meta = json.loads((folder / "Entrenamiento.json").read_text())
    models = []
    for i, row in enumerate(meta):
        p = folder / f"pesos/color{i}.npz"
        if sha(p) != row["sha256"] or sha(HERE / "red69.py") != row["model"] or i != row["index"]:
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
    z, t, scale, curve, local = [torch.stack(v, 1).cpu().numpy() for v in zip(*outputs, strict=True)]
    vis = obs["vis"]
    tail = curve[:, :, -6:].mean(2)
    arms = local[:, :, -6:].mean(2)
    d = obs["clean"][..., 3]
    clip = (obs["rgb"][:, :, :13].max(-1) >= 251).mean((1, 2))
    # Medir cambio desde la primera parte visible hasta el final y acuerdo de las zonas.
    drop = d[:, 1:5].mean(1) - d[:, -6:].mean(1)
    features = np.stack(
        (z, t, scale, tail, curve[:, :, 1:5].mean(-1), arms.mean(2), arms.std(2)), axis=-1
    )
    if not np.isfinite(features).all():
        raise ValueError("Estimación no finita.")
    return [
        dict(
            models=m.tolist(),
            witness=observed,
            visible=float(w.mean()),
            interrupted=bool(np.any((w[1:-1].mean(1) < 0.55) & (w[2:].mean(1) < 0.55))),
            drop=float(np.median(f)),
            regions=int(np.sum(f > 0.06)),
            clip=float(c),
        )
        for m, w, f, c, observed in zip(features, vis, drop, clip, witness(obs), strict=True)
    ]
