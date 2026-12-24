"""Separar ajuste del diagnóstico por película. Las parejas se abren solo en la auditoría."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import numpy as np

from optica451 import FEATURES, HERE, features, read, score

ROOT = HERE.parents[1] / "build"
WORK = ROOT / "ciclos450"
DATA = ROOT / "ciclos444"
SOURCES = {
    "436R": ROOT / "ciclos432/bancor",
    "442": ROOT / "ciclos438/banco",
    "444": DATA / "banco",
    "454": WORK / "banco",
}


def task(job):
    import cv2 as cv

    cv.setNumThreads(1)
    path, digest = job
    assert sha256(path.read_bytes()).hexdigest() == digest
    return features(read(path))


def sample():
    refs = json.loads((HERE.parent / "Ciclos444/Codec444.json").read_text())
    seeds = {p[k]: p["seed"] for p in refs["pairs"] for k in ("key", "control")}
    rows = []
    jobs = []
    for p in refs["proofs"]:
        for q, folder in [(18, "codec444"), (28, "banco")]:
            path = DATA / folder / "clips" / (p["key"] + ".mp4")
            jobs.append((path, p["sha" + str(q)]))
            rows.append({"key": p["key"], "hand": seeds[p["key"]], "crf": q})
    assert len(jobs) == 256
    with ProcessPoolExecutor(3) as pool:
        for row, v in zip(rows, pool.map(task, jobs, chunksize=4), strict=True):
            row["features"] = v
    return rows


def fit(rows):
    from scipy.optimize import minimize
    from scipy.special import expit

    x = np.array([[r["features"][k] for k in FEATURES] for r in rows])
    y = np.array([int(r["crf"] == 28) for r in rows])
    center = x.mean(0)
    scale = x.std(0).clip(1e-6)
    a = np.column_stack(((x - center) / scale, np.ones(len(rows))))

    def objective(w):
        pred = a @ w
        val = (np.logaddexp(0, pred) - pred * y).mean() + 0.05 * np.sum(w[:-1] ** 2)
        grad = (a.T @ (expit(pred) - y)) / len(y) + 0.10 * np.r_[w[:-1], 0.0]
        return val, grad

    result = minimize(objective, np.zeros(a.shape[1]), jac=True, method="L-BFGS-B")
    if not result.success:
        raise ValueError(result.message)
    return {
        "features": list(FEATURES),
        "center": center.tolist(),
        "scale": scale.tolist(),
        "coef": result.x[:-1].tolist(),
        "offset": float(result.x[-1]),
    }


def metrics(rows):
    a, b = [
        np.array([r["score"] for r in rows if r["crf"] == q and r["score"] is not None])
        for q in (18, 28)
    ]
    d = b[:, None] - a[None, :]
    return {
        "n": len(rows),
        "missing": len(rows) - len(a) - len(b),
        "correct": int((a < 0.5).sum() + (b >= 0.5).sum()),
        "correct18": int((a < 0.5).sum()),
        "correct28": int((b >= 0.5).sum()),
        "auc": float(((d > 0) + 0.5 * (d == 0)).mean()),
        "median18": float(np.median(a)),
        "median28": float(np.median(b)),
    }


def pairs(rows):
    bykey = {}
    for row in rows:
        bykey.setdefault(row["key"], {})[row["crf"]] = row["score"]
    d = np.array([v[28] - v[18] for v in bykey.values()])
    return {"n": len(bykey), "wins": int((d > 0).sum()), "median": float(np.median(d))}


def dump(path, items):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def train(rows):
    hands = sorted({r["hand"] for r in rows})
    assert len(hands) == 32 and len(rows) == 256
    folds = {}
    for h in hands:
        trainset = [r for r in rows if r["hand"] != h]
        test = [r for r in rows if r["hand"] == h]
        assert len(trainset) == 248 and len(test) == 8
        assert not ({r["key"] for r in test} & {r["key"] for r in trainset})
        weights = fit(trainset)
        for r in test:
            r["score"] = score(r["features"], weights)
        folds[h] = weights
    dump(WORK / "pliegues451.json", folds)
    result = {
        "hands": len(hands),
        "summary": metrics(rows),
        "paired": pairs(rows),
        "observations": rows,
    }
    dump(HERE / "Desarrollo451.json", result)
    dump(HERE / "Pesos451.json", fit(rows))
    print(result["summary"], result["paired"])


def bank(name, tag=None):
    folder = SOURCES[name]
    if name == "454":
        from banco454 import GROUPS

        paths = [folder / f"meta/{s}.json" for s in GROUPS[tag]]
    else:
        paths = sorted((folder / "meta").glob("31*.json"))
    records = [r for path in paths for r in json.loads(path.read_text())]
    assert len(records) == len({r["key"] for r in records})
    if name != "454":
        assert len(records) == {"436R": 960, "442": 960, "444": 528}[name]
    weights = json.loads((HERE / "Pesos451.json").read_text())
    folds = json.loads((WORK / "pliegues451.json").read_text()) if name == "444" else {}
    joints = [(folder / "clips" / (r["key"] + ".mp4"), r["sha"]) for r in records]
    scores = {}
    with ProcessPoolExecutor(3) as pool:
        for r, v in zip(records, pool.map(task, joints, chunksize=5), strict=True):
            # La semilla solo se usa como índice de validación cruzada del banco 444.
            current = folds.get(str(r["seed"]), weights)
            scores[r["key"]] = score(v, current) if v is not None else None
    dest = WORK / f"optica{name}.json"
    if name == "454":
        dump(WORK / f"optica454_{tag}.json", scores)
        scores = {
            k: v
            for g in GROUPS
            if (p := WORK / f"optica454_{g}.json").is_file()
            for k, v in json.loads(p.read_text()).items()
        }
    dump(dest, scores)
    print(name, tag, len(scores), flush=True)


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    mode = sys.argv[1]
    if mode == "extraer":
        dump(WORK / "ejemplos451.json", sample())
    elif mode == "ajustar":
        train(json.loads((WORK / "ejemplos451.json").read_text()))
    elif mode == "historicos":
        for source in ("444", "442", "436R"):
            bank(source)
    elif mode == "454":
        for tag in sys.argv[2:]:
            bank("454", tag)
    else:
        raise ValueError(mode)
