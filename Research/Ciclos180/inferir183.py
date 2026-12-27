"""Modelo retrospectivo en las cuatro configuraciones predefinidas."""

from functools import lru_cache
import numpy as np
import torch
from train183 import Net
from datos180 import ROOT, W, DEV


@lru_cache
def load(index):
    net = Net(index)
    with np.load(ROOT / "nube/pesos" / f"{index}.npz") as f:
        net.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
    return net.eval()


@torch.inference_mode()
def infer(x):
    out = []
    for start in range(0, len(x), 96):
        inputs = torch.as_tensor(x[start : start + 96], dtype=torch.float32)
        out.append(
            torch.stack([load(j)(inputs).softmax(1) for j in range(8)], 1).cpu().numpy()
        )
    z = np.concatenate(out, 0)
    np.testing.assert_allclose(z.sum(2), 1, atol=1e-6)
    return z


def add(a, z):
    families = z.reshape(len(z), 4, 2, 39).mean(2)
    a.update(
        gpu=z.mean(1),
        simple=families[:, ::2].mean(1),
        dense=families[:, 1::2].mean(1),
        disagreement=z[:, :, -1].std(1),
        familyGap=abs(families[:, 1::2, -1].mean(1) - families[:, ::2, -1].mean(1)),
    )
    return a


def process(k):
    torch.set_num_threads(1)
    with np.load(W / f"celdas{k}.npz") as d:
        a = infer(d["x"])
    np.save(W / f"gpu{k}.npy", a)
    print(k, len(a), flush=True)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(3) as pool:
        list(pool.map(process, DEV))
