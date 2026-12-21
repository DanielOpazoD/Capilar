"""Inferencia individual sin claves, controles ni objetivos simulados."""

from functools import lru_cache
import torch
import numpy as np
from datos186 import ROOT, W, A, DEV, transform
from train189 import Net


@lru_cache
def net(i):
    m = Net(i)
    with np.load(ROOT / "nube/pesos" / f"{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.tensor(f[k]) for k in f})
    return m.eval()


@torch.inference_mode()
def infer(x, phase=False):
    allpred = []
    errors = []
    for i in range(0, len(x), 64):
        block = torch.as_tensor(x[i : i + 64], dtype=torch.float32)
        pred = []
        forecasts = []
        for j in range(6 if phase else 8):
            pred.append(net(j)(block).softmax(-1))
            if j >= 4 and not phase:
                c, f = net(j).forecast(block)
                forecasts.append(f)
        allpred.append(torch.stack(pred, 1).numpy())
        if not phase:
            f = torch.stack(forecasts).mean(0)
            e = c[:, 16:] - f[:, 12:-4]
            flat = c[:, 16:] - c[:, 12:-4]
            errors.append(
                torch.stack(
                    [
                        e.abs().mean((1, 2)),
                        flat.abs().mean((1, 2)),
                        e.mean((1, 2)),
                        e[:, -4:].mean((1, 2)),
                        e.mean(2).std(1),
                        e.mean(2).cumsum(1).abs().amax(1),
                    ],
                    1,
                ).numpy()
            )
    z = np.concatenate(allpred)
    np.testing.assert_allclose(z.sum(-1), 1, atol=1e-5)
    return z.reshape(len(z), -1, 2, 39).mean(2), np.concatenate(
        errors
    ) if errors else None


def phase188(x):
    # Segunda fase con 37 ventanas reales y final común. Redistribuir probabilidades a la rejilla original.
    shifted = np.zeros((len(x), 38, 92), "f")
    shifted[:, :37, :66] = x[:, 1::2]
    shifted[:, 37, :66] = x[:, -1]
    q = infer(shifted, True)[0][:, 2]
    aligned = q.copy()
    aligned[:, :37] -= 0.5 * q[:, :37]
    aligned[:, 1:38] += 0.5 * q[:, :37]
    return aligned


def dev():
    torch.set_num_threads(2)
    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as f:
            z, err = infer(transform(f["x"]))
            np.savez(W / f"pred{k}.npz", keys=f["keys"], z=z, err=err)
        print("inferido", k, flush=True)


if __name__ == "__main__":
    dev()
