"""Distribuciones por ventana. Las memorias de las redes comparten las imágenes."""

import numpy as np
import torch
from functools import lru_cache
from datos174 import ROOT, W, profiles
from train174 import Net
import fisica176 as fisica


@lru_cache
def network(index):
    net = Net(index)
    with np.load(ROOT / "nube" / "pesos" / f"{index}.npz", allow_pickle=False) as f:
        net.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
    return net.eval()


@torch.inference_mode()
def neural(x):
    out = []
    for i in range(0, len(x), 96):
        v = torch.as_tensor(x[i : i + 96], dtype=torch.float32)
        logits, aux, off = zip(*(network(j)(v) for j in range(8)))
        probs = torch.stack(logits, 1).softmax(-1)
        out.append(
            dict(
                n=probs.mean(1).numpy(),
                unc=probs[:, :, -1, -1].std(1).numpy(),
                offset=torch.stack(off).mean(0).numpy(),
                residual=torch.stack(aux).mean(0)[:, :, 0].numpy(),
            )
        )
    return {k: np.concatenate([a[k] for a in out]) for k in out[0]}


def previous(x):
    from inferir170 import infer

    a = infer(x)
    return dict(
        old=a["pmf"].mean(1),
        spread=a["pmf"][:, :, -1].std(1),
        deficit=a["level"][:, :, -3:].mean((1, 2)),
        sd=a["sd"][:, :, -3:].mean((1, 2)),
        sustain=a["sustain"][:, :, -2:].mean((1, 2)),
    )


def infer(x):
    return dict(f=fisica.infer(x), **previous(x), **neural(x))


def prepare(k, stage):
    torch.set_num_threads(1)
    rr, x = profiles(k)
    if stage == "old":
        d = previous(x)
    elif stage == "phys":
        d = dict(f=fisica.infer(x))
    elif stage == "net":
        d = neural(x)
    else:
        raise ValueError(stage)
    np.savez(W / f"{stage}{k}.npz", **d)
    print(k, stage, len(x), flush=True)


def load(k):
    d = {}
    for name in ["old", "phys", "net"]:
        with np.load(W / f"{name}{k}.npz") as f:
            d.update(dict(f))
    return d


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    import sys

    with ProcessPoolExecutor(3) as pool:
        list(pool.map(prepare, [149, 155, 161, 167], [sys.argv[1]] * 4))
