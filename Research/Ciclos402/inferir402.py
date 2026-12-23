"""La distribución de tiempo es condicional a que exista un cruce."""

import json
from functools import lru_cache

import numpy as np
import torch

from train402 import Model
from verificar402 import DIR, HERE, verify

NAMES = ("normal", "restaurado", "especial", "ambos", "conjunto")
BINS = np.arange(38) * 0.25 + 0.5
FILE = HERE / "Calibracion402.json"


@lru_cache(maxsize=16)
def net(i):
    m = Model(bool((i // 4) % 2), i >= 8)
    with np.load(DIR / "pesos" / f"color{i}.npz", allow_pickle=False) as f:
        m.load_state_dict({k: torch.from_numpy(v) for k, v in f.items()})
    return m.eval()


@torch.inference_mode()
@torch.backends.nnpack.flags(enabled=False)
def raw(x):
    if x.ndim != 3 or x.shape[1:] != (38, 124) or not np.isfinite(x).all():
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
    from inferir387 import soft
    from inferir396 import calibrate as previous

    cal = previous(a[:, :, :198], rows, idx)
    target = np.array([rows[i]["T"] or 0 for i in idx])
    target = np.where(
        target == 0,
        9,
        np.where(
            target < 7, 0, np.where(target > 8.5, 8, 1 + np.rint(4 * (target - 7)))
        ),
    ).astype(int)
    choices = []
    for temp in np.arange(6, 41) / 10:
        p = soft(a[8:, idx, 198:], temp).mean(0)
        loss = -np.log(p[np.arange(len(target)), target].clip(1e-10)).mean()
        choices.append([float(temp), float(loss)])
    cal.update(
        grid_near=choices,
        near=min(choices, key=lambda r: r[1])[0],
        near_counts=np.bincount(target, minlength=10).tolist(),
    )
    return cal


def summarize(a, cal, compact=False):
    from inferir387 import soft
    from inferir396 import NAMES as old
    from inferir396 import summarize as previous

    if (
        a.ndim != 3
        or a.shape[0] != 16
        or a.shape[-1] != 208
        or not np.isfinite(a).all()
    ):
        raise ValueError("Salida inválida")
    first = previous(a[:, :, :198], cal, compact)
    result = [{} for _ in first]
    for j, (name, prior) in enumerate(zip(NAMES, old, strict=True)):
        q = a if j == 4 else a[4 * j : 4 * j + 4]
        specialist = q[8:] if j == 4 else q
        times = soft(q[:, :, 3:41], cal["timing"]) @ BINS
        spread = times.std(0)
        scores = soft(specialist[:, :, 198:], cal["near"]).mean(0)
        for i, row in enumerate(first):
            item = row[prior]
            p = scores[i]
            if j >= 2:
                before = p[1:5]
                item.update(
                    near=float(1 - p[9]),
                    nearLate=float(p[5:9].sum()),
                    nearShort=float(p[:5].sum()),
                    nearBand=float(p[1:8].sum()),
                    nearTime=float(
                        before @ np.arange(7, 8, 0.25) / max(1e-12, before.sum())
                    ),
                    nearMass=float(before.sum()),
                )
            else:
                item.update(
                    near=item["event"],
                    nearLate=item["event"] * item["p8"],
                    nearShort=item["event"] * (1 - item["p8"]),
                    nearBand=0.0,
                    nearTime=item["before"],
                    nearMass=0.0,
                )
            item["spread"] = float(spread[i])
            result[i][name] = item
    return result


def predict(x):
    return summarize(raw(x), json.loads(FILE.read_text()))


def development():
    from datos402 import V, split

    torch.set_num_threads(1)
    verify()
    rows = json.loads((V / "previos.json").read_text())
    idx = np.load(V / "calibra.npy")
    assert all(split(i, rows[i]["seed"]) == "calibra" for i in idx)
    x = np.load(V / "features.npy", mmap_mode="r")
    base = 6944
    a = raw(x[base:].copy())
    cal = calibrate(a, rows[base:], idx - base)
    FILE.write_text(json.dumps(cal, indent=2) + "\n")
    print(cal["classes"], cal["timing"], cal["near"], cal["near_counts"], flush=True)
    np.save(V / "valid.npy", a)
    with (V / "screen.jsonl").open("w") as out:
        for row in summarize(a, cal, True):
            out.write(json.dumps(row, allow_nan=False) + "\n")
    print("Política lista", len(a[0]), flush=True)
    with (V / "dev.jsonl").open("w") as out:
        for j in range(0, base, 256):
            for row in summarize(raw(x[j : min(j + 256, base)].copy()), cal, True):
                out.write(json.dumps(row, allow_nan=False) + "\n")
        out.write((V / "screen.jsonl").read_text())
    print("Listo", len(rows), flush=True)


if __name__ == "__main__":
    development()
