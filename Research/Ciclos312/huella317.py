"""Piloto separado de la evaluación 317. Solo 125, 131, 137 y 143, una toma limpia por mano."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1] / "build"
FILE = ROOT / "Huella317.csv"
TRAIN = (125, 131, 137)
TEST = 143


def descriptor(rest, hold):
    """Explorar si el extremo de la huella corrige el centro de la silueta."""
    import cv2 as cv

    from tejido312 import previous

    pre = previous(rest, hold)
    if pre is None:
        return None
    p = pre.center
    r = pre.radius
    diff = np.linalg.norm(cv.GaussianBlur(hold - rest, (7, 7), 1.5), axis=-1)
    _, labels, stats, _ = cv.connectedComponentsWithStats(
        (diff > max(14, 0.22 * np.quantile(diff, 0.992))).astype("u1")
    )
    y, x = np.where(labels == 1 + np.argmax(stats[1:, cv.CC_STAT_AREA]))
    a, b = np.quantile(x, [0.02, 0.98])
    side = 1 if a < 143 - b else -1
    u = side * (x - p[0]) / r
    v = (y - p[1]) / r
    tip = u.max()
    z = [pre.direction[0] * side, r / 20]
    for frac in [0.1, 0.4, 0.7, 1, 1.4]:
        ind = u >= tip - frac
        lo, mid, hi = np.quantile(v[ind], [0.1, 0.5, 0.9])
        z.extend([np.median(u[ind]), mid, hi - lo, 0.5 * (lo + hi)])
    for frac in [0.4, 0.8, 1.2]:
        mask = (u * u + v * v) < frac * frac
        if mask.sum() < 5:
            return None
        weights = diff[y[mask], x[mask]]
        z.extend(
            [
                u[mask].mean(),
                v[mask].mean(),
                np.average(u[mask], weights=weights),
                np.average(v[mask], weights=weights),
            ]
        )
    return p, r, side, np.asarray(z)


def jobs():
    for k in (*TRAIN, TEST):
        folder = BASE / f"ciclos{k - 5}/estres"
        rows = json.loads((folder / "reto.json").read_text())
        assert len(rows) == 768
        for r in rows[::8]:
            assert r["arm90"] == "limpio"
            yield k, folder / "reto/clips" / (r["key"] + ".mp4"), r


def observe(job):
    from textura71 import SCALE

    from registro313 import windows

    k, path, r = job
    info = {"cohort": k, "seed": r["seed"], "key": r["key"]}
    f = windows(path)
    if f is None:
        return info
    images, hold, _ = f
    z = descriptor(images[0], hold)
    if z is None:
        return info
    center, radius, side, features = z
    # La etiqueta solo se consulta una vez terminada la extracción.
    goal = (np.asarray(r["xy"][0]) + 0.5) * SCALE - 0.5
    return (
        info
        | {
            "x": center[0],
            "y": center[1],
            "side": side,
            "radius": radius,
            "goalX": goal[0],
            "goalY": goal[1],
        }
        | {f"f{i}": n for i, n in enumerate(features)}
    )


def export():
    from extraer314 import init

    with ProcessPoolExecutor(2, initializer=init) as pool:
        rows = []
        for r in pool.map(observe, jobs()):
            rows.append(r)
            if len(rows) % 32 == 0:
                print(len(rows), flush=True)
    with FILE.open("w", newline="") as f:
        w = csv.DictWriter(
            f, sorted(set().union(*(r.keys() for r in rows))), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def fit(x, y, alpha):
    mu = x.mean(0)
    sd = x.std(0).clip(0.01)
    a = (x - mu) / sd
    offset = y.mean(0)
    w = np.linalg.solve(a.T @ a + alpha * np.eye(a.shape[1]), a.T @ (y - offset))
    return {
        "mu": mu.tolist(),
        "sd": sd.tolist(),
        "intercept": offset.tolist(),
        "weights": w.tolist(),
    }


def apply(params, x):
    return (x - params["mu"]) / params["sd"] @ np.asarray(params["weights"]) + params[
        "intercept"
    ]


def audit():
    with FILE.open() as f:
        all_rows = list(csv.DictReader(f))
    assert len(all_rows) == len({r["seed"] for r in all_rows}) == 384
    rows = [r for r in all_rows if r["x"]]
    keys = sorted(k for k in rows[0] if k.startswith("f"))
    x = np.array([[float(r[k]) for k in keys] for r in rows])
    g = np.array([int(r["cohort"]) for r in rows])
    signs = np.array([[float(r["side"]), 1.0] for r in rows])
    radius = np.array([float(r["radius"]) for r in rows])
    delta = np.array(
        [
            [float(r["goalX"]) - float(r["x"]), float(r["goalY"]) - float(r["y"])]
            for r in rows
        ]
    )
    y = delta * signs / radius[:, None]
    train = np.isin(g, TRAIN)
    valid = g == TEST
    assert (train ^ valid).all()
    scores = {}
    for alpha in (1, 10, 100, 1000):
        errs = []
        for fold in TRAIN:
            use = train & (g != fold)
            m = g == fold
            err = apply(fit(x[use], y[use], alpha), x[m]) - y[m]
            errs.extend(np.linalg.norm(err, axis=1) * radius[m])
        scores[alpha] = float(np.mean(errs))
    choice = min(scores, key=scores.get)
    model = fit(x[train], y[train], choice)
    goal = delta[valid]
    baseline = np.linalg.norm(goal, axis=1)
    error = np.linalg.norm(
        goal - apply(model, x[valid]) * signs[valid] * radius[valid, None], axis=1
    )

    def metrics(err):
        return {
            "mean": float(err.mean()),
            "median": float(np.median(err)),
            "p90": float(np.quantile(err, 0.9)),
            "within3": int((err < 3).sum()),
            "over10": int((err >= 10).sum()),
        }

    out = {
        "train": int(train.sum()),
        "test": int(valid.sum()),
        "oof": scores,
        "choice": choice,
        "baseline": metrics(baseline),
        "estimated": metrics(error),
        "better": int((error < baseline).sum()),
        "features": keys,
        "model": model,
    }
    print({k: v for k, v in out.items() if k not in ("features", "model")})
    (ROOT / "Huella317.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "--exportar" in sys.argv:
        export()
    audit()
