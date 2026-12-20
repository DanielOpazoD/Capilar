"""Pronóstico causal por ventana y relojes de la toma completa."""

from bancos132 import folder, source, PAST, NEW
from pesos134 import load
from inferir128 import reduce
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch, sys


@torch.inference_mode()
def infer(nets, x):
    results = []
    for i in range(0, len(x), 96):
        block = torch.as_tensor(x[i : i + 96], dtype=torch.float32)
        data = [m(block) for m in nets]

        def parts(j):
            return np.stack([m[j].numpy() for m in data], 1)

        z = reduce([parts(j) for j in [0, 1, 2, 3, 4, 5, 7, 14, 15, 16, 17, 18, 19]])
        quantiles = parts(20)
        z.update(
            q=quantiles.mean(1),
            qStd=quantiles[..., 1].std(1),
            prob=torch.stack([a[21].sigmoid() for a in data]).mean(0).numpy(),
        )
        results.append(z)
    out = {k: np.concatenate([v[k] for v in results]) for k in results[0]}
    assert all(np.isfinite(a).all() for a in out.values())
    assert (
        np.diff(out["q"], axis=-1).min() >= -1e-6
        and np.diff(out["prob"], axis=-1).max() <= 1e-6
    )
    return out


def process(k):
    torch.set_num_threads(1)
    dest = folder(k)
    dest.mkdir(parents=True, exist_ok=True)
    x = np.load(source(k) / "x.npy")
    z = infer(load(), x)
    np.savez(dest / "134.tmp.npz", **z)
    (dest / "134.tmp.npz").replace(dest / "134.npz")
    print(k, len(x), flush=True)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(process, PAST))
