"""La distribución de tiempo es condicional a que exista un cruce."""

import json
from functools import lru_cache

import numpy as np
import torch

from train396 import Model
from verificar396 import DIR, HERE, verify

NAMES = ("normal", "local", "especial", "ambos", "conjunto")
BINS = np.arange(38) * 0.25 + 0.5
FILE = HERE / "Calibracion396.json"


@lru_cache(maxsize=16)
def net(i):
    m = Model(bool((i // 4) % 2), i >= 8)
    with np.load(DIR / "pesos" / f"color{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
    return m.eval()


@torch.inference_mode()
@torch.backends.nnpack.flags(enabled=False)
def raw(x):
    if x.ndim != 3 or x.shape[1:] != (38, 96) or not np.isfinite(x).all():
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


def calibrate(a, rows, idx):
    from inferir387 import fit, soft

    cal = fit(a, rows, idx)
    target = np.array(
        [
            2 + int(rows[i]["T"] >= 8)
            if rows[i]["T"]
            else int(rows[i]["case"] == "detenida")
            for i in idx
        ]
    )
    scores = a[:, idx, 118:122]
    loss = []
    for t in np.arange(6, 31) / 10:
        p = soft(scores, t).mean(0)
        ce = -np.log(np.maximum(1e-12, p[np.arange(len(target)), target])).mean()
        loss.append([float(t), float(ce)])
    cal.update(
        side=min(loss, key=lambda x: x[1])[0],
        grid_side=loss,
        counts=np.bincount(target, minlength=4).tolist(),
    )
    return cal


def summarize(a, cal, compact=False):
    from inferir387 import soft
    from inferir393 import summarize as previous

    if a.ndim != 3 or a.shape[0] != 16 or a.shape[2] != 198 or not np.isfinite(a).all():
        raise ValueError("Forma o valor no válido")
    initial = previous(a[:, :, :118], cal)
    result = [{} for _ in initial]
    for j, key in enumerate(("normal", "doble", "pares", "ambos", "conjunto")):
        name = NAMES[j]
        q = a[4 * j : 4 * j + 4] if j < 4 else a
        states = soft(q[:, :, 118:122], cal["side"])
        probs = states.mean(0)
        # Solo los brazos especializados supervisan de forma explícita cada experto.
        dedicated = a[8:] if j == 4 else q
        slow = soft(dedicated[:, :, 160:198], cal["timing"]).mean(0)
        for i, row in enumerate(initial):
            z = row[key]
            cdf = slow[i].cumsum()
            z["twoClock"] = float(np.interp(0.5 * cdf[29], cdf[:30], BINS[:30] + 0.125))
            z["twoLong"] = float(slow[i, 30:].sum())
            for k, label in enumerate(["P0", "Ps", "Pshort", "Plong"]):
                z[label] = float(probs[i, k])
            z["longMin"] = float(states[:, i, 3].min())
            z["shortMin"] = float(states[:, i, 2].min())
            z["stateLow"] = float(states[:, i, 2:].sum(1).min())
            if compact:
                for label in ("density", "d", "trace"):
                    del z[label]
            result[i][name] = z
    return result


def predict(x):
    return summarize(raw(x), json.loads(FILE.read_text()))


def development():
    from datos396 import U, split

    torch.set_num_threads(1)
    verify()
    rows = json.loads((U / "previos.json").read_text())
    idx = np.load(U / "calibra.npy")
    assert all(split(i, int(rows[i]["seed"])) == "calibra" for i in idx)
    x = np.load(U / "features.npy", mmap_mode="r")
    a = raw(x[6944:].copy())
    cal = calibrate(a, rows[6944:], idx - 6944)
    FILE.write_text(json.dumps(cal, indent=2) + "\n")
    print(cal["classes"], cal["timing"], cal["side"], cal["counts"], flush=True)
    np.save(U / "valid.npy", a)
    with (U / "dev.jsonl").open("w") as out:
        for j in range(0, len(x), 256):
            b = (
                raw(x[j : j + 256].copy())
                if j < 6944
                else a[:, j - 6944 : j - 6944 + 256]
            )
            for r in summarize(b, cal, compact=True):
                out.write(json.dumps(r, allow_nan=False) + "\n")
    print("Listo", len(rows))


if __name__ == "__main__":
    development()
