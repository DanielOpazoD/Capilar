"""Respuesta ante iluminación local y clasificación de la frontera de ocho segundos."""

import json
import numpy as np
from datos470 import HERE, WORK


def auc(p, y):
    a = np.array(p)
    z = np.asarray(y, bool)
    if not z.any() or z.all():
        return None
    d = a[z, None] - a[~z][None, :]
    return float(((d > 0) + 0.5 * (d == 0)).mean())


def stats(y, p):
    p = np.asarray(p)
    y = np.array(y, dtype=bool)
    return dict(
        n=len(p),
        positive=int(y.sum()),
        auc=auc(p, y),
        brier=float(np.mean((p - y) ** 2)),
        true=int(((p >= 0.5) & y).sum()),
        false=int(((p >= 0.5) & ~y).sum()),
    )


def effect(rows):
    ok = [r for r in rows if r["valid"] and r["spatial"]["support"] >= 0.5]
    d = {"valid": len(ok), "all": len(rows)}
    for task, subset in [
        ("event", [r for r in ok if r["case"] != "nula"]),
        ("late", [r for r in ok if r["T"]]),
        ("near", [r for r in ok if r["T"] and r["T"] >= 7]),
    ]:
        early = task == "event"
        key = "cross" if early else "late"
        y = [bool(r["T"]) if early else r["T"] >= 8 for r in subset]
        z = d[task] = {}
        for m in ("gpu", "deep"):
            z[m] = stats(y, [r[m][key] for r in subset])
        for m in (
            ["base", "light", "boundary", "joint", "event"]
            if early
            else ["baseLate", "lightLate", "boundaryLate", "jointLate", "late", "mass8"]
        ):
            z[m] = stats(y, [r["spatial"][m] for r in subset])
    return d


def shift(x, side):
    out = x.copy()
    coords = np.array([[i, j] for j in range(-2, 3) for i in range(-2, 3)])
    area = np.exp(-((coords - [1.2 * side, 0.5]) ** 2).sum(-1) / 2.3)
    path = 1 / (1 + np.exp(-(np.arange(19) - 11) / 2))
    z = out[:, :, :100].reshape(len(out), 19, 25, 4)
    delta = (
        path[None, :, None, None]
        * area[None, None, :, None]
        * np.array([0.02, 0.045, -0.005])
        * side
    )
    z[:, :, :, :3] += z[:, :, :, 3:] * delta
    out[:, :, :100] = z.reshape(len(out), 19, 100)
    return out


def main(rows):
    from evaluar442 import worker_init
    from inferir471 import predict

    worker_init()
    d = {
        k: effect(g)
        for k, g in [("total", rows)]
        + [(str(c), [r for r in rows if r["crf"] == c]) for c in [0, 18, 28]]
    }
    x = np.concatenate(
        [np.load(WORK / f"patch472{tag}.npy") for tag in ("examen", "replica")]
    )
    ok = np.array([r["valid"] and r["spatial"]["support"] >= 0.5 for r in rows])
    d["intervention"] = {}
    for side in (-1, 1):
        after = predict(shift(x, side))
        out = {}
        for key in ["base", "light", "boundary", "joint", "event", "late"]:
            a = np.array([r["spatial"][key] for r in rows])[ok]
            b = np.array([r[key] for r in after])[ok]
            out[key] = dict(
                absolute=float(abs(a - b).mean()),
                changed=int(((a >= 0.5) != (b >= 0.5)).sum()),
            )
        d["intervention"][side] = out
    (HERE / "Diagnostico470.json").write_text(
        json.dumps(d, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main(list(map(json.loads, (HERE / "Evaluacion472.jsonl").read_text().splitlines())))
