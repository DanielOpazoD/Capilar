"""Análisis posterior con los mismos videos, el mismo voto y una malla temporal común."""

import numpy as np
import torch
from capas66 import save
from inferir73 import load as old
from ordenar73 import raw

from banco74 import HERE, HOME, TEST
from base74 import NEW, read
from inferir74 import load
from politica_b74 import verify


def metrics(y, t):
    error = y - t[:, None]
    return {
        "n": len(y),
        "bias": error.mean(0).tolist(),
        "mae": np.abs(error).mean(0).tolist(),
        "hits": (abs(error) < 0.5).sum(0).tolist(),
    }


@torch.inference_mode()
def forecast(x, a, b):
    device = next(a[0].parameters()).device
    d = (
        torch.from_numpy(
            np.pad(x, ((0, 96 - len(x)), (0, 0), (0, 0), (0, 0)), mode="edge")
        )
        .float()
        .to(device)
    )
    y = torch.stack([m(d)[0] for m in a], 1)[: len(x)].cpu().numpy()
    q = [m(d) for m in b]
    z = torch.stack([item[0] for item in q], 1)[: len(x)].cpu().numpy()
    last = torch.stack([item[3][:, 18:] for item in q], 1)[: len(x)]
    grid = 0.5 + torch.arange(18, 38, device=device) * 0.25
    narrow = (last.softmax(-1) * grid).sum(-1).cpu().numpy()
    return np.median(
        np.stack([y[:, :, 1], z[:, :, 1], y[:, :, 2], narrow, z[:, :, 2]], -1), axis=1
    )


def main():
    verify()
    torch.set_num_threads(1)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    a, b = ([m.to(device) for m in models] for models in (old(), load()))
    times = []
    truth = []
    for group in NEW:
        for name in TEST:
            scenes, obs, x = raw(HOME / group, name)
            ids = {r["key"] for r in read(HOME / f"pares-{group}-{name}.json")}
            i = [j for j, p in enumerate(scenes) if p["key"] in ids]
            assert len(i) == len(ids)
            offset = np.array([obs[k]["start"] - scenes[k]["start"] for k in i])
            pred = np.concatenate(
                [forecast(x[i[n : n + 96]], a, b) for n in range(0, len(i), 96)]
            )
            times.extend(pred + offset[:, None])
            truth.extend(scenes[k]["T"] for k in i)
            print(group, name, len(i), flush=True)
    t = np.array(truth)
    y = np.stack(times)
    assert y.shape == (960, 5) and np.isfinite(y).all()
    out = {
        name: metrics(y[k], t[k])
        for name, k in (
            ("todos", t > 0),
            ("cortos", t < 5.5),
            ("lentos", t >= 6),
            ("extremos", t >= 7.5),
        )
    }
    save(
        HERE / "Rango.json",
        {
            "columns": ["direct73", "direct74", "grid73", "grid74restricted", "grid74"],
            "groups": out,
        },
    )


if __name__ == "__main__":
    main()
