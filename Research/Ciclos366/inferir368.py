"""Contrastar la señal con los relojes. No recibe identidad, luz impuesta ni T90."""

import numpy as np
import torch

from red367 import decode


def summarize(inputs, arm="pares"):
    torch.set_num_threads(1)
    views = [decode(inputs[k], arm) for k in ("std", "minus", "plus")]
    main = views[0]

    def all_values(key):
        return np.stack([u[key] for u in views])

    d = all_values("d")
    early = d[:, :, 29:32].mean(2)
    # Se exige evidencia tardía sin anclar tres ventanas a un instante de cruce fijo.
    last = d[:, :, -2:].mean(2)
    t = all_values("t")
    u = {
        "mean": main["t"],
        "dev": main["sd"],
        "floorT": t.min(0),
        "ceilingT": t.max(0),
        "event": main["event"],
        "least": all_values("event").min(0),
        "rare": main["minEvent"],
        "late": main["late"],
        "chance": main["p8"],
        "pmin": all_values("p8").min(0),
        "pmax": all_values("p8").max(0),
        "end": d[0, :, -3:].mean(1),
        "endWorst": last.max(0),
        "endBest": last.min(0),
        "d8": d[0, :, 30],
        "d8min": d[:, :, 30].min(0),
        "d8max": d[:, :, 30].max(0),
        "progress": (early - last).min(0),
        "sigmaD": main["d_sd"],
        "width": np.sqrt(
            (
                main["prob"]
                * (np.arange(38)[None] * 0.25 + 0.5 - main["t"][:, None]) ** 2
            ).sum(1)
        ),
    }
    return [{k: float(v[i]) for k, v in u.items()} for i in range(len(t[0]))], main["d"]


def compare_arms(inputs):
    q = {}
    for arm in ("simple", "pares"):
        u, d = summarize(inputs, arm)
        q[arm] = u, d
    return q
