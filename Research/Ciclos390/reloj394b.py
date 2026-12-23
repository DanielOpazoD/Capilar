"""Traslado del contraste al reloj en las manos históricas del piloto 391."""

import json
import os
from hashlib import sha256
from pathlib import Path

for k in (
    "VECLIB_MAXIMUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
):
    os.environ[k] = "1"

import numpy as np

import color391 as c

HERE = Path(__file__).resolve().parent
ARMS = ("crf28", "causal2", "aux4")
SEED = 39402
INPUT = "907f97bd86d3e0685cd0860090e903d4c919a5b285c197577f716d301c97133b"
PLAN = "8a1123846b0eb436229e80ce573086d76e1566e248702260aaaec4d128b0fda5"


def digest(row):
    feeds = sorted(row["hashes"]["encoded"][0])
    return sha256("".join(feeds).encode()).hexdigest()


def source(data):
    """La identidad sirve solo para la partición y la auditoría posterior."""
    rows = sorted(data["cases"], key=digest)
    assert len(rows) == len({digest(r) for r in rows}) == 100
    assert not set(data["fitted"]["seeds"]) & {r["seed"] for r in rows}
    assert all(r["T"] >= 6 and r["stop"] < 0.9 for r in rows)
    k = np.asarray(data["fitted"]["params"]["crf28"]["raw_moment"])
    signals = {arm: [] for arm in ARMS}
    for r in rows:
        for rgb, direct in zip(r["rgb"], r["crf28"]["direct"], strict=True):
            signals["crf28"].append(direct)
            signals["causal2"].append(c.causal(direct, c.encode(rgb, 2), 2, k))
            signals["aux4"].append(c.interpolate(c.encode(rgb, 4), 4))
    x = {a: np.reshape(s, (100, 2, 38)) for a, s in signals.items()}
    y = np.asarray([[r["T"], 0.0] for r in rows])
    return rows, x, y


def features(signals):
    x = np.asarray(signals, float)
    if x.ndim != 2 or x.shape[1] != 38 or not np.isfinite(x).all():
        raise ValueError("Se necesita una matriz de 38 ventanas ópticas")
    z = np.column_stack([x[:, i : i + 4].mean(1) for i in range(0, 38, 4)])
    normalized = z / np.maximum(np.abs(z[:, :1]), 2.0)
    return np.column_stack([z, np.diff(z, axis=1), normalized, x[:, -8:].mean(1)])


def kernel(x, z):
    p = x @ z.T / x.shape[1]
    d = (x**2).mean(1)[:, None] + (z**2).mean(1)[None] - 2 * p
    return (p + np.exp(-0.5 * np.maximum(0.0, d))) / 2


def fit(raw, target):
    """Umbrales y etiquetas de examen nunca son argumentos de entrenamiento."""
    x = features(raw)
    y = np.asarray(target, float)
    if y.shape != (len(x),) or not np.isfinite(y).all():
        raise ValueError("Objetivo inválido")
    offset = x.mean(0)
    scale = np.maximum(x.std(0), 0.1)
    x = ((x - offset) / scale).clip(-4, 4)
    center = y.mean()
    w = np.linalg.solve(kernel(x, x) + 0.5 * np.eye(len(x)), y - center)

    def predict(signal):
        z = ((features(signal) - offset) / scale).clip(-4, 4)
        return center + kernel(z, x) @ w

    return predict


def reader(train, labels, neg):
    valid = labels > 0
    detector = fit(train, 2 * valid.astype(float) - 1)
    clock = fit(train[valid], labels[valid])
    prior = np.median(labels[valid])
    limit = detector(neg).max()

    def evaluate(signal):
        s = detector(signal)
        return np.column_stack(
            [s, clock(signal), np.full(len(s), limit), np.full(len(s), prior)]
        )

    return evaluate


def partition(seed):
    rng = np.random.default_rng(seed)
    groups = rng.permutation(100).reshape(5, 20)
    for k, exam in enumerate(groups):
        calibration = groups[(k + 1) % 5]
        train = np.concatenate([groups[(k + i) % 5] for i in range(2, 5)])
        assert len(np.unique(np.r_[train, calibration, exam])) == 100
        yield k, train, calibration, exam, rng.permutation(120), rng.permutation(40)


def run(x, y, seed):
    """Invocar un lector ciego por partición y deshacer la permutación al final."""
    o = np.full((100, 2, 4), np.nan)
    folds = np.full(100, -1)
    for k, train, cal, test, it, iv in partition(seed):
        assert (folds[test] < 0).all()
        tx = x[train].reshape(-1, 38)[it]
        ty = y[train].reshape(-1)[it]
        neg = x[cal][y[cal] == 0]
        predict = reader(tx, ty, neg)
        flat = x[test].reshape(-1, 38)[iv]
        o[test] = predict(flat)[np.argsort(iv)].reshape(20, 2, 4)
        folds[test] = k
    assert (folds >= 0).all() and np.isfinite(o).all()
    return o, folds


def concordance(s, folds):
    """Solo cruces entre manos distintas y dentro del mismo examen."""
    n = 0
    total = 0
    for k in np.unique(folds):
        pair = s[folds == k]
        delta = pair[:, 0, None] - pair[None, :, 1]
        z = delta[~np.eye(len(pair), dtype=bool)]
        n += (z > 0).sum() + 0.5 * (z == 0).sum()
        total += len(z)
    return float(n / total)


def events(x, y, o):
    truth = y[:, 0]
    s, t, limit, prior = np.moveaxis(o, 2, 0)
    below = t[:, 0] < 8
    same = below == (truth < 8)
    dt = t[:, 0] - truth
    accepted, alarm = (s > limit).T
    right = (np.abs(dt) < 0.5) & same
    useful = accepted & same & (right | ~below)
    return {
        "error": abs(dt),
        "signed": dt,
        "prior_error": abs(prior[:, 0] - truth),
        "right": right,
        "order": s[:, 0] > s[:, 1],
        "tie": s[:, 0] == s[:, 1],
        "margin": s[:, 0] - s[:, 1],
        "accepted": accepted,
        "alarm": alarm,
        "number": accepted & below,
        "under": accepted & below & ~same,
        "over": accepted & ~below & ~same,
        "useful": useful,
        "paired_useful": useful & ~alarm,
        "tail": -x[:, :, -8:].mean(2),
    }


def score(x, y, o, folds):
    e = events(x, y, o)
    b = y[:, 0] < 8
    summary = {}
    for name, u in (("all", np.ones(len(y), bool)), ("under8", b), ("from8", ~b)):
        summary[name] = {
            k: int(z[u].sum()) if z.dtype == bool else float(z[u].mean())
            for k, z in e.items()
            if k != "tail"
        }
        a = u & e["number"]
        summary[name]["n"] = int(u.sum())
        summary[name]["number_error"] = float(e["error"][a].mean()) if a.any() else None
        summary[name]["correct_number"] = int((a & e["right"]).sum())
    tail = e["tail"]
    summary["auc"] = concordance(o[:, :, 0], folds)
    summary["simple"] = {
        "auc": concordance(tail, folds),
        "order": int((tail[:, 0] > tail[:, 1]).sum()),
        "tie": int((tail[:, 0] == tail[:, 1]).sum()),
    }
    return summary


def comp(old, new, y):
    rng = np.random.default_rng(39403)
    b = y[:, 0] < 8
    idx = np.hstack([rng.choice(np.flatnonzero(z), (10000, z.sum())) for z in (b, ~b)])

    def diff(metric):
        x = new[metric].astype(float) - old[metric].astype(float)
        lo, hi = np.quantile(x[idx].mean(1), [0.025, 0.975])
        return {
            "delta": float(x.mean()),
            "lo": float(lo),
            "hi": float(hi),
            "increased": int((x > 0).sum()),
            "decreased": int((x < 0).sum()),
        }

    same = new["number"] & old["number"]
    return {
        **{
            k: diff(k) for k in ("error", "right", "order", "alarm", "useful", "number")
        },
        "shared": {
            "n": int(same.sum()),
            "old_mae": float(old["error"][same].mean()) if same.any() else None,
            "new_mae": float(new["error"][same].mean()) if same.any() else None,
        },
    }


def describe(o, y, folds):
    """Exploración posterior sobre predicciones guardadas, sin modificar decisiones."""
    s = o[:, :, 0]
    t = o[:, 0, 1]
    mid = s.mean(1)
    delta = (s[:, 0] - s[:, 1]) / 2
    offset = np.array([mid[folds == k].mean() for k in folds])
    variance = ((s - offset[:, None]) ** 2).mean()
    common = ((mid - offset) ** 2).mean()
    assert np.isclose(variance, common + (delta**2).mean())
    return {
        "common_fraction": float(common / variance) if variance > 0 else None,
        "time_sd": float(t.std()),
        "truth_sd": float(y[:, 0].std()),
        "within_tolerance": int((np.abs(t - y[:, 0]) < 0.5).sum()),
    }


def study(data):
    rows, x, y = source(data)
    results = {}
    posthoc = {}
    repeat = []
    trace = [{"seed": row["seed"], "T": row["T"], "stop": row["stop"]} for row in rows]
    pred = {}
    for r in range(20):
        trial = {}
        for arm in ARMS:
            o, folds = run(x[arm], y, SEED + r)
            q = score(x[arm], y, o, folds)
            trial[arm] = {
                **q["all"],
                "auc": q["auc"],
                "under8_useful": q["under8"]["useful"],
            }
            if not r:
                results[arm] = q
                posthoc[arm] = describe(o, y, folds)
                pred[arm] = events(x[arm], y, o)
                for i, row in enumerate(trace):
                    row["fold"] = int(folds[i])
                    row[arm] = {
                        "scores": o[i, :, 0].tolist(),
                        "seconds": o[i, :, 1].tolist(),
                        "limit": float(o[i, 0, 2]),
                        "prior": float(o[i, 0, 3]),
                    }
        repeat.append(trial)
    change = {arm: comp(pred["crf28"], pred[arm], y) for arm in ARMS[1:]}
    return {
        "input": INPUT,
        "protocol": PLAN,
        "seed": SEED,
        "score": results,
        "delta": change,
        "rows": trace,
        "sensitivity": repeat,
        "posthoc": posthoc,
    }


def read():
    p = (HERE / "Perfiles391.json").read_bytes()
    if (
        sha256(p).hexdigest() != INPUT
        or sha256((HERE / "Protocolo394b.md").read_bytes()).hexdigest() != PLAN
    ):
        raise RuntimeError("Las huellas del perfil histórico o del protocolo cambiaron")
    return json.loads(p)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Se requieren las aserciones de diseño")
    answer = study(read())
    (HERE / "Reloj394b.json").write_text(
        json.dumps(answer, indent=2, allow_nan=False) + "\n"
    )
    print(
        json.dumps({arm: obj["all"] for arm, obj in answer["score"].items()}, indent=2)
    )
