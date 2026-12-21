"""Misma inferencia para cada video. No se usa el control emparejado."""

from functools import lru_cache
import torch
import numpy as np
from train207 import Net
from rutas204 import ROOT, U, A, DEV
from datos186 import transform


@lru_cache
def network(i):
    m = Net(i)
    with np.load(ROOT / "nube/pesos" / f"{i}.npz") as f:
        m.load_state_dict({k: torch.from_numpy(f[k]) for k in f})
    return m.eval()


@torch.inference_mode()
def infer(x):
    blocks = []
    for d in torch.as_tensor(x, dtype=torch.float32).split(80):
        samples = []
        for i in range(8):
            logits, risk, _, _, near, q = network(i)(d, aux=True, optical=True)
            samples.append(
                torch.cat(
                    [
                        logits.softmax(1),
                        risk.sigmoid(),
                        near.sigmoid()[:, None],
                        q.flatten(1),
                    ],
                    1,
                )
            )
        blocks.append(torch.stack(samples, 1).numpy())
    z = np.concatenate(blocks).astype(float)
    assert z.shape == (len(x), 8, 156) and np.isfinite(z).all()
    assert np.all(z[:, :, 39] <= z[:, :, 40] + 2e-6) and np.all(
        z[:, :, 40] + z[:, :, 38] <= 1 + 2e-6
    )
    return z.reshape(len(x), 4, 2, -1).mean(2)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as f:
            z = infer(transform(f["x"]))
            np.savez(U / f"pred{k}.npz", z=z, keys=f["keys"])
            print("inferido", k, flush=True)
