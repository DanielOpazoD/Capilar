"""Predicciones por brazo. Ningún dato de la toma emparejada entra en el lector."""

from functools import lru_cache
import numpy as np
import torch
from train201 import Net
from bases import A, ROOT, V as W, DEV
from datos186 import transform


@lru_cache
def load(i):
    m = Net(i)
    with np.load(ROOT / "nube/pesos" / f"{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.tensor(f[k]) for k in f})
    return m.eval()


@torch.inference_mode()
def infer(x):
    out = []
    for start in range(0, len(x), 96):
        data = torch.tensor(x[start : start + 96], dtype=torch.float32)
        samples = []
        for i in range(8):
            logits, risk, _, _ = load(i)(data, aux=True)
            samples.append(torch.cat([logits.softmax(-1), risk.sigmoid()], 1))
        out.append(torch.stack(samples, 1).numpy())
    pred = np.concatenate(out)
    assert pred.shape == (len(x), 8, 41) and np.isfinite(pred).all()
    return pred.reshape(-1, 4, 2, 41).mean(2)


if __name__ == "__main__":
    torch.set_num_threads(1)
    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as f:
            z = infer(transform(f["x"]))
            np.savez(W / f"pred{k}.npz", keys=f["keys"], z=z)
            print("inferido", k, flush=True)
