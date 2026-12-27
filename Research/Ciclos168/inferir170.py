"""Inferencia causal y retrospectiva separadas sobre el mismo registro."""

from concurrent.futures import ProcessPoolExecutor
import torch
import numpy as np
from pesos170 import load
from bancos168 import CACHE, folder, source, PAST


@torch.inference_mode()
def block(nets, x):
    result = []
    for net in nets:
        now, instant, sustain, _, _, f = net(x)
        level, tail, state, loc, sd = net.retrospective(f)
        result.append(
            dict(
                now=now,
                instant=instant,
                sustain=sustain,
                level=level,
                tail=tail,
                state=state,
                pmf=loc.softmax(1),
                sd=sd,
            )
        )
    return {
        k: torch.stack([s[k] for s in result], 1)
        .reshape(len(x), 4, 3, -1)
        .mean(2)
        .numpy()
        for k in result[0]
    }


def infer(x, nets=None):
    nets = load() if nets is None else nets
    assert len(nets) == 12 and x.shape[1:] == (38, 244)
    outputs = [
        block(nets, torch.as_tensor(x[i : i + 80], dtype=torch.float32))
        for i in range(0, len(x), 80)
    ]
    out = {k: np.concatenate([r[k] for r in outputs]) for k in outputs[0]}
    assert all(np.isfinite(a).all() for a in out.values())
    np.testing.assert_allclose(out["pmf"].sum(2), 1, atol=2e-6)
    return out


def process(k):
    torch.set_num_threads(1)
    dest = folder(k)
    dest.mkdir(exist_ok=True, parents=True)
    if k in ("rgb", "mov"):
        with np.load(CACHE / "domains.npz") as data:
            x = data[k]
    else:
        x = np.load(source(k) / "x.npy")
    np.savez(dest / "170.tmp.npz", **infer(x))
    (dest / "170.tmp.npz").replace(dest / "170.npz")
    print(k, len(x), flush=True)


if __name__ == "__main__":
    with ProcessPoolExecutor(5) as pool:
        list(pool.map(process, ["mov", "rgb", *reversed(PAST)]))
