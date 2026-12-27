"""La distribución de tiempo es condicional a que exista un cruce."""

import json
from functools import lru_cache

import numpy as np
import torch

from train420 import Model
from verificar420 import DIR, HERE

NAMES = ("ancla", "gradiente", "zonas", "ambos", "conjunto")
BINS = np.arange(38) * 0.25 + 0.5
FILE = HERE / "Calibracion420.json"


@lru_cache(maxsize=16)
def net(i):
    m = Model(True, True)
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
        p = soft(a[:, idx, 198:208], temp).mean(0)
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
        or a.shape[-1] != 298
        or not np.isfinite(a).all()
    ):
        raise ValueError("Salida inválida")
    first = previous(a[:, :, :198], cal, compact)
    result = [{} for _ in first]
    for j, (name, prior) in enumerate(zip(NAMES, old, strict=True)):
        q = a if j == 4 else a[4 * j : 4 * j + 4]
        times = soft(q[:, :, 3:41], cal["timing"]) @ BINS
        spread = times.std(0)
        scores = soft(q[:, :, 198:208], cal["near"]).mean(0)
        for i, row in enumerate(first):
            item = row[prior]
            p = scores[i]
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
            # La predicción de velocidad está centrada en siete segundos en entrenamiento.
            offsets = q[:, i, 208].astype(float)
            item["speed"] = float(offsets.mean())
            item["anchored"] = 7.0 + item["speed"]
            item["anchorSD"] = float(offsets.std())
            item["slopeEnd"] = float(q[:, i, 242:247].mean())
            item["spread"] = float(spread[i])
            gap = q[:, i, 247:285].astype(float)
            item["gap8"] = float(gap[:, 30].mean())
            item["gapEnd"] = float(gap[:, -2:].mean())
            item["gapSD"] = float(gap[:, -2:].mean(1).std())
            if not compact:
                item["gapTrace"] = gap.mean(0).tolist()
            # Las ocho redes con vía espacial tienen etiquetas locales de orden.
            trained = q[8:] if j == 4 else q if j >= 2 else None
            if trained is None:
                item["zoneVote"] = item["zoneFloor"] = item["zoneSD"] = None
            else:
                u = trained[:, i, 285:298].astype(float)
                votes = (1 / (1 + np.exp(-u.clip(-32, 32)))).mean(0)
                item["zoneVote"] = float(votes.mean())
                item["zoneFloor"] = float(np.quantile(votes, 0.20))
                item["zoneSD"] = float(votes.std())
                if not compact:
                    item["zones"] = votes.tolist()
            result[i][name] = item
    return result


def clock_shift(x, delta):
    # Desplazar únicamente el T90 de la primera lectura, sin alterar la película ni su origen.
    if not np.isfinite(delta):
        raise ValueError("Desplazamiento inválido")
    z = x.copy()
    z[:, :, 24] -= delta
    z[:, :, 25] = np.tanh(z[:, :, 24] * 1.8)
    z[:, :, 26] += delta
    return z


def complete(x, cal, compact=False):
    from inferir387 import soft

    result = summarize(raw(x), cal, compact)
    early = raw(clock_shift(x, -0.5))
    late = raw(clock_shift(x, 0.5))
    for j, name in enumerate(NAMES):
        idx = slice(4 * j, 4 * j + 4) if j < 4 else slice(None)
        u = soft(early[idx, :, :3], cal["classes"]).mean(0)[:, 2]
        v = soft(late[idx, :, :3], cal["classes"]).mean(0)[:, 2]
        delta = (late[idx, :, 208] - early[idx, :, 208]).mean(0)
        for i, row in enumerate(result):
            d = row[name]
            d["weakEvent"] = float(min(u[i], v[i], d["event"]))
            d["clockEffect"] = float(delta[i])
    return result


def predict(x):
    return complete(x, json.loads(FILE.read_text()))
