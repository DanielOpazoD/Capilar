"""Inferencia de solo imágenes. Sin T90, control, ojo del simulador, tiempos ni identidad de la mano."""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch

from red66 import SCALE, Net

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build/r66"
WEIGHTS = HERE / "pesos"
DEVICE = os.environ.get("DEVICE66", "mps" if torch.backends.mps.is_available() else "cpu")


def load(index, device=DEVICE, folder=None):
    folder = Path(folder or WEIGHTS)
    model = Net(index)
    with np.load(folder / f"capas{index}.npz", allow_pickle=False) as z:
        model.load_state_dict({k: torch.from_numpy(v) for k, v in z.items()}, strict=True)
    return model.to(device).eval()


@torch.inference_mode()
def infer(net, images):
    assert images.ndim == 5 and images.shape[2:] == (80, 48, 3) and images.dtype == np.uint8
    data = torch.from_numpy(np.ascontiguousarray(images)).to(next(net.parameters()).device)
    logits, scores = net(data)
    maps = logits.sigmoid().cpu().numpy() / np.array(SCALE, np.float32)[None, None, :, None, None]
    q = scores.sigmoid().cpu().numpy()
    if not (np.isfinite(maps).all() and np.isfinite(q).all()):
        raise ValueError("Predicción no finita")
    return maps, q


def predict(name, indices=(0, 1, 2)):
    from banco66 import seeds
    from capas66 import sha

    folder = ROOT / "pred"
    folder.mkdir(exist_ok=True)
    models = {k: load(k) for k in indices}
    ids = seeds(name)
    start = time.monotonic()
    for seed in ids:
        with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as source:
            x = source["rgb"]
        payload = {}
        for k, net in models.items():
            m, q = infer(net, x)
            payload[f"m{k}"] = np.rint(m * 255).astype("u1")
            payload[f"q{k}"] = q
        np.savez(folder / f"{seed}.npz", **payload)
    seal = {str(k): sha(WEIGHTS / f"capas{k}.npz") for k in indices}
    (folder / (name + ".json")).write_text(json.dumps(seal))
    print("Mapas", name, len(ids), DEVICE, round(time.monotonic() - start, 2), flush=True)


def recover(name, indices=(0, 1, 2)):
    from banco66 import seeds
    from capas66 import sha

    folder = ROOT / "pred"
    seal = json.loads((folder / (name + ".json")).read_text())
    assert all(seal[str(k)] == sha(WEIGHTS / f"capas{k}.npz") for k in indices)
    for seed in seeds(name):
        with np.load(folder / f"{seed}.npz", allow_pickle=False) as pred:
            yield seed, [(pred[f"m{k}"].astype("f") / 255.0, pred[f"q{k}"]) for k in indices]


def causal(name, count=200):
    from banco66 import seeds
    from capas66 import save

    torch.manual_seed(345)
    rng = np.random.default_rng(66771)
    nets = [load(i) for i in range(3)]
    worst = np.zeros(3)
    worstcut = worst.copy()
    tested = 0
    for seed in seeds(name):
        with np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as source:
            x = source["rgb"][: count - tested]
        cut = int(rng.integers(9, len(x[0]) - 2))
        other = x.copy()
        other[:, cut:] = rng.integers(0, 256, other[:, cut:].shape, dtype=np.uint8)
        for i, net in enumerate(nets):
            full = infer(net, x)
            disturbed = infer(net, other)
            truncated = infer(net, x[:, :cut])

            def delta(outputs):
                return max(float(np.abs(a[:, :cut] - b[:, :cut]).max()) for a, b in zip(full, outputs))

            worst[i] = max(worst[i], delta(disturbed))
            worstcut[i] = max(worstcut[i], delta(truncated))
        tested += len(x)
        if tested == count:
            break
    result = dict(clips=tested, changed=worst.tolist(), short=worstcut.tolist(), device=DEVICE)
    print("Causalidad", result, flush=True)
    assert tested == count and max(*worst, *worstcut) < 0.0001
    save(ROOT / "causal.json", result)


if __name__ == "__main__":
    torch.set_num_threads(3)
    for name in sys.argv[1:]:
        if name == "causal":
            causal("ajuste")
        else:
            predict(name)
