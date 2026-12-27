"""Sólo el tensor de imagen. Las proyecciones se conservan aparte de la evidencia."""

import torch
import numpy as np
from bancos150 import folder, source, PAST
from pesos152 import load
from concurrent.futures import ProcessPoolExecutor


@torch.inference_mode()
def block(nets, x, project, check_static):
    n = len(x)
    outputs = []
    for net in nets:
        level, vote, stable, sigma, color, f = net(x)
        out = dict(level=level, vote=vote, stable=stable, sigma=sigma)
        if project:
            out["clean"] = color
            for key, value in zip(
                ("exp", "neural", "weight", "hybrid"), net.project(level, f)
            ):
                out[key] = value
        if check_static:
            # Congelar la óptica a partir de la ventana centrada a 5,75 s.
            # La diferencia nunca se usa para exigir una duración mínima del T90.
            frozen = x.clone()
            frozen[:, 22:] = x[:, 21:22]
            _, a, b, *_ = net(frozen)
            out.update(freeze=a[:, -1], flat=b[:, -1])
        outputs.append(out)
    return {
        k: torch.stack([d[k] for d in outputs], 1)
        .reshape(n, 4, 3, *v.shape[1:])
        .mean(2)
        .numpy()
        for k, v in outputs[0].items()
    }


def infer(x, project=False, check_static=True, nets=None):
    if nets is None:
        nets = load()
    assert len(nets) == 12 and x.shape[1:] == (38, 244) and len(x) > 0
    results = [
        block(
            nets,
            torch.as_tensor(x[i : i + 96], dtype=torch.float32),
            project,
            check_static,
        )
        for i in range(0, len(x), 96)
    ]
    result = {k: np.concatenate([d[k] for d in results]) for k in results[0]}
    assert all(np.isfinite(a).all() for a in result.values())
    return result


def process(k):
    torch.set_num_threads(1)
    dest = folder(k)
    dest.mkdir(parents=True, exist_ok=True)
    x = np.load(source(k) / "x.npy")
    y = infer(x, True, False)
    y.pop("clean")
    np.savez(dest / "152.tmp.npz", **y)
    (dest / "152.tmp.npz").replace(dest / "152.npz")
    print(k, len(x), flush=True)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(process, reversed(PAST)))
