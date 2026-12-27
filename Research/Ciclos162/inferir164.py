"""Estimar el estado pasado con evidencia ya observada. Los instantes aún no confirmables quedan fuera."""

from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
from pesos164 import load
from bancos162 import folder, source, PAST


@torch.inference_mode()
def block(nets, x):
    n = len(x)
    outs = []
    for net in nets:
        level, vote, stable, sigma, _, f = net(x)
        later = net.confirm(f)
        outs.append(
            dict(
                level=level,
                vote=vote,
                stable=stable,
                sigma=sigma,
                half=later[:, :, 0],
                one=later[:, :, 1],
            )
        )
    return {
        k: torch.stack([row[k] for row in outs], 1).reshape(n, 4, 3, 38).mean(2).numpy()
        for k in outs[0]
    }


def infer(x, nets=None):
    nets = load() if nets is None else nets
    assert len(nets) == 12 and x.shape[1:] == (38, 244) and len(x)
    result = [
        block(nets, torch.as_tensor(x[i : i + 96], dtype=torch.float32))
        for i in range(0, len(x), 96)
    ]
    out = {k: np.concatenate([r[k] for r in result]) for k in result[0]}
    assert all(np.isfinite(a).all() for a in out.values())
    return out


@torch.inference_mode()
def color(x, direct=False):
    data = torch.as_tensor(x[:, :, 178:], dtype=torch.float32)
    nets = [m for m in load() if m.family % 2]
    raw = data[:, :, 14:].unflatten(2, (13, 4))[:, :, :, :3]
    if direct:
        return raw.numpy(), np.zeros(raw.shape[:2], float)
    avg = []
    g = []
    for net in nets:
        _, delta, q = net.repair(data)
        gain = ((q.sigmoid() - 0.45) / 0.45).clamp(0, 1)
        avg.append(raw + gain[:, :, :, None] * delta)
        g.append(gain[:, :, 0])
    return torch.stack(avg).mean(0).numpy(), torch.stack(g).mean(0).numpy()


def process(k):
    torch.set_num_threads(1)
    dest = folder(k)
    dest.mkdir(parents=True, exist_ok=True)
    x = np.load(source(k) / "x.npy")
    np.savez(dest / "164.tmp.npz", **infer(x))
    (dest / "164.tmp.npz").replace(dest / "164.npz")
    print(k, len(x), flush=True)


if __name__ == "__main__":
    with ProcessPoolExecutor(5) as pool:
        list(pool.map(process, reversed(PAST)))
