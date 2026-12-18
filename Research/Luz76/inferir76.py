"""Inferencia a ciegas por secuencia, sin metadatos de escena ni estado del simulador."""

import json

import numpy as np
import torch
from capas66 import sha
from red73 import __file__ as encoder

from bancos76 import HERE
from red76 import Net


def load():
    from pathlib import Path

    cards = json.loads((HERE / "Entrenamiento.json").read_text())
    if [c["index"] for c in cards] != list(range(33)):
        raise ValueError("Se requieren las 33 redes de 76")
    networks = []
    for i, c in enumerate(cards):
        source = HERE / "pesos" / f"color{i}.npz"
        if (
            sha(source) != c["sha256"]
            or c["model"] != sha(HERE / "red76.py")
            or c["clocks"] != sha(HERE.parent / "Especialistas75" / "red75.py")
            or c["base"] != sha(HERE.parent / "Revision74" / "red74.py")
            or c["encoder"] != sha(Path(encoder))
        ):
            raise ValueError("La red difiere de la versión entrenada")
        with np.load(source, allow_pickle=False) as f:
            net = Net(i)
            net.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
        assert all(torch.isfinite(p).all() for p in net.parameters())
        assert sum(v.numel() for v in net.parameters()) == c["parameters"]
        networks.append(net.eval())
    return networks


@torch.inference_mode()
def predict(models, x, trace=False):
    if x.shape[1:] != (38, 13, 24) or not np.isfinite(x).all():
        raise ValueError(
            "Las observaciones han de tener 38 ventanas, 13 zonas y 24 canales"
        )
    device = next(models[0].parameters()).device
    d = torch.from_numpy(np.ascontiguousarray(x)).float().to(device)
    results = []
    curves = []
    for net in models:
        y, h, _, _, _ = net(d)
        survival = h[:, :, 6].exp()
        if trace:
            curves.append(
                torch.stack(
                    (0.28 * h[..., 0], 1 - survival, torch.sigmoid(h[..., 3])), 2
                )
            )
        mass = (
            torch.cat((torch.ones_like(survival[:, :1]), survival[:, :-1]), 1)
            - survival
        )
        time = (mass * net.grid).sum(1) / mass.sum(1).clamp_min(1e-5)
        if device.type == "cpu":
            assert torch.all(mass >= -1e-6)
        results.append(
            torch.cat(
                (
                    y[:, :28],
                    torch.stack(
                        [
                            time,
                            1 - survival[:, -1],
                            1 - survival[:, 27],
                            h[:, -1, 3],
                            h[:, -3:, 0].mean(1) * 0.28,
                        ],
                        1,
                    ),
                    y[:, 28:],
                ),
                1,
            )
        )
    a = torch.stack(results, 1).cpu().numpy()
    if not np.isfinite(a).all():
        raise ValueError("Modelo inestable")
    if trace:
        return a, torch.stack(curves, 1).cpu().median(1).values.numpy()
    return a
