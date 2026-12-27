"""La distribución de tiempo es condicional a que exista un cruce."""

import json
from functools import lru_cache

import numpy as np
import torch

from train378 import Model
from verificar379 import DIR, HERE, verify


NAMES = ("normal", "local", "errores", "ambos", "conjunto")
BINS = np.arange(38) * 0.25 + 0.5
FILE = HERE / "Calibracion380.json"


@lru_cache(maxsize=16)
def net(i):
    m = Model(bool((i // 4) % 2))
    with np.load(DIR / "pesos" / f"color{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
    return m.eval()


@torch.inference_mode()
@torch.backends.nnpack.flags(enabled=False)
def raw(x):
    if x.ndim != 3 or x.shape[1:] != (38, 56) or not np.isfinite(x).all():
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


def soft(a, temp=1.0):
    s = a.astype("d") / temp
    p = np.exp(s - s.max(axis=-1, keepdims=True))
    return p / p.sum(axis=-1, keepdims=True)


def fit(a, rows, idx):
    y = np.array([rows[i]["T"] or 0 for i in idx])
    cls = np.array(
        [
            2 if r else int(rows[i]["case"] == "detenida")
            for r, i in zip(y, idx, strict=True)
        ]
    )
    q = a[:, idx]
    yes = y > 0
    stats = []
    for temp in np.arange(6, 21) / 10:
        p = soft(q[:, :, :3], temp).mean(0)
        time = soft(q[:, yes, 3:41], temp).mean(0)
        ce = -np.log(p[np.arange(len(idx)), cls].clip(1e-10)).mean()
        crps = ((time.cumsum(1) - (BINS >= y[yes, None])) ** 2).sum(1).mean() * 0.25
        stats.append([float(temp), float(ce), float(crps)])
    return {
        "n": len(idx),
        "events": int(yes.sum()),
        "classes": min(stats, key=lambda r: r[1])[0],
        "timing": min(stats, key=lambda r: r[2])[0],
        "grid": stats,
    }


def summarize(scores, cal):
    n = scores.shape[1]
    rows = [{} for _ in range(n)]
    for j, name in enumerate(NAMES):
        a = scores[j * 4 : j * 4 + 4] if j < 4 else scores
        p = soft(a[:, :, :3], cal["classes"])
        c = p.mean(0)
        prob = soft(a[:, :, 3:41], cal["timing"])
        q = prob.mean(0)
        times = prob @ BINS
        z = a[:, :, 41:].mean(0, dtype="d")
        cdf = q.cumsum(1)
        for i, r in enumerate(rows):
            t = times[:, i]
            lower, median, upper = np.interp([0.05, 0.5, 0.95], cdf[i], BINS + 0.125)
            r[name] = {
                "event": float(c[i, 2]),
                "stop": float(c[i, 1]),
                "raw": float(soft(a[:, i, :3])[:, 2].mean()),
                "min": float(p[:, i, 2].min()),
                "p8": float(q[i, 30:].sum()),
                "time": float(t.mean()),
                "sd": float(t.std()),
                "low": float(lower),
                "median": float(median),
                "high": float(upper),
                "end": float(z[i, -2:].mean()),
                "d8": float(z[i, 30]),
                "d": z[i].tolist(),
                "density": q[i].tolist(),
            }
    return rows


def predict(x):
    return summarize(raw(x), json.loads(FILE.read_text()))


if __name__ == "__main__":
    from datos378 import Y

    torch.set_num_threads(1)
    verify()
    a = raw(np.load(Y / "features.npy", allow_pickle=False))
    np.save(Y / "logits.npy", a)
    rows = json.loads((Y / "previos.json").read_text())
    idx = np.load(Y / "calibra.npy", allow_pickle=False)
    assert all(i >= 5264 and not int(rows[i]["seed"]) % 2 for i in idx)
    cal = fit(a, rows, idx)
    FILE.write_text(json.dumps(cal, indent=2) + "\n")
    print(cal["classes"], cal["timing"], flush=True)
    out = summarize(a, cal)
    for case in out:
        for v in case.values():
            del v["density"], v["d"]
    (Y / "pred.json").write_text(json.dumps(out, allow_nan=False))
