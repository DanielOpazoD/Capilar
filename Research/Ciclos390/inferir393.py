"""La distribución de tiempo es condicional a que exista un cruce."""

import json
from functools import lru_cache

import numpy as np
import torch

from train393 import Model
from verificar393 import DIR, HERE, verify

NAMES = ("normal", "doble", "pares", "ambos", "conjunto")
BINS = np.arange(38) * 0.25 + 0.5
FILE = HERE / "Calibracion393.json"


@lru_cache(maxsize=16)
def net(i):
    m = Model(bool((i // 4) % 2), i >= 8)
    with np.load(DIR / "pesos" / f"color{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
    return m.eval()


@torch.inference_mode()
@torch.backends.nnpack.flags(enabled=False)
def raw(x):
    if x.ndim != 3 or x.shape[1:] != (38, 72) or not np.isfinite(x).all():
        raise ValueError("Entrada inválida")
    result = []
    for block in torch.from_numpy(x).split(128):
        result.append(
            np.stack(
                [torch.cat(net(i)(block), dim=1).numpy() for i in range(16)], axis=0
            )
        )
    a = np.concatenate(result, axis=1)
    if not np.isfinite(a).all():
        raise ValueError("Predicción no finita")
    return a


def summarize(a, cal):
    from inferir387 import summarize as baseline

    result = baseline(a[:, :, :80], cal)
    prob = 1 / (1 + np.exp(-np.clip(a[:, :, 80:].astype(float), -60.0, 60.0)))
    for j, arm in enumerate(("normal", "doble", "pares", "ambos", "conjunto")):
        selected = prob[j * 4 : j * 4 + 4] if j < 4 else prob
        byframe = selected.mean(0)
        for i, w in enumerate(result):
            q = w[arm]
            q["ended"] = float(byframe[i, -2:].mean())
            q["at8"] = float(byframe[i, 30])
            q["endLow"] = float(selected[:, i, -2:].mean(1).min())
            q["trace"] = byframe[i].tolist()
    return result


def predict(x):
    return summarize(raw(x), json.loads(FILE.read_text()))


if __name__ == "__main__":
    from inferir387 import fit

    from datos393 import Z

    torch.set_num_threads(1)
    verify()
    x = np.load(Z / "features.npy")
    rows = json.loads((Z / "previos.json").read_text())
    a = raw(x[6944:])
    np.save(Z / "valid.npy", a)
    idx = np.load(Z / "calibra.npy")
    assert all(i >= 6944 and not int(rows[i]["seed"]) % 2 for i in idx)
    cal = fit(a, rows[6944:], idx - 6944)
    FILE.write_text(json.dumps(cal, indent=2) + "\n")
    print(cal["classes"], cal["timing"], flush=True)
    b = np.concatenate([raw(x[:6944]), a], axis=1)
    np.save(Z / "logits.npy", b)
    print("Completado", b.shape)
