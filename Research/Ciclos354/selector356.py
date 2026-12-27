"""Predicción del beneficio por video. Preserva admisión, marca y lado de la referencia."""

import json
from collections import Counter
from functools import lru_cache

import numpy as np
from politica351 import configuration, decision

from banco354 import HERE, B
from medir355 import DEVELOP
from respaldo357 import supported

PARAM = HERE / "Selector356.json"
OPTIONS = ("mezcla", "nueva", "escala", "consenso")


@lru_cache
def config():
    return configuration()


def options(o, m):
    mix = decision(o, m, config())[0]["mezcla"]
    return [
        mix["t"],
        m["clock"],
        m["directa"],
        0.45 * m["clock"] + 0.35 * m["directa"] + 0.20 * m["t"],
    ]


def features(o, m, c):
    t = o["t"]
    return np.array(
        [
            t,
            max(t - 5.5, 0),
            max(3.0 - t, 0),
            c,
            c - t,
            abs(c - t),
            m["clock"] - t,
            m["t"] - t,
            m["snr"],
            np.log1p(m["amplitude"]),
            m["clip"],
            m["tail"],
            m["spread"],
            m["optical"],
            abs(m["optical"]),
            m["drift"],
            m["error"],
            m["disp"],
            m["sigma"],
            m["high"] - m["low"],
            m["event"],
            m["late8"],
            m["rank"],
            m["coherence"],
            m["residual"],
            abs(c - m["clock"]),
            abs(c - m["t"]),
            abs(c - m["directa"]),
            m["support"],
            m["conflict"],
        ],
        float,
    )


def eligible(o, m, c):
    return (
        supported(m)
        and o["side"] != 0
        and o["side"] == (1 if c >= 8 else -1)
        and abs(c - o["t"]) > 0.001
        and m["high"] - m["low"] < 0.85
    )


def cost(value, t):
    e = abs(value - t)
    hit = e < 0.5 and (value >= 8) == (t >= 8)
    return min(e, 2.5) + 0.42 * (e >= 1) - 0.64 * hit


def fit(rows, ridge):
    models = []
    for j in range(len(OPTIONS)):
        subset = []
        for r in rows:
            c = r["options"][j]
            o, m = r["base"], r["m"]
            if eligible(o, m, c):
                subset.append(
                    (
                        r["seed"],
                        features(o, m, c),
                        cost(o["t"], r["T"]) - cost(c, r["T"]),
                    )
                )
        count = Counter(i for i, _, _ in subset)
        assert len(count) >= 6
        w = np.array([1 / np.sqrt(count[i]) for i, _, _ in subset])
        w /= w.mean()
        x = np.stack([v for _, v, _ in subset])
        y = np.array([v for _, _, v in subset])
        mu = np.average(x, axis=0, weights=w)
        sd = np.sqrt(np.average((x - mu) ** 2, axis=0, weights=w)).clip(0.04)
        a = np.column_stack([np.ones(len(x)), np.clip((x - mu) / sd, -2.5, 2.5)])
        reg = np.eye(a.shape[1]) * ridge
        reg[0, 0] = 12.0
        theta = np.linalg.solve(a.T @ (a * w[:, None]) + reg, a.T @ (y * w))
        models.append(
            {"n": len(x), "mu": mu.tolist(), "sd": sd.tolist(), "theta": theta.tolist()}
        )
    return models


def gains(o, m, candidates, models):
    v = [0.0]
    for c, cfg in zip(candidates, models, strict=True):
        if not eligible(o, m, c):
            v.append(-10.0)
        else:
            z = np.clip((features(o, m, c) - cfg["mu"]) / cfg["sd"], -2.5, 2.5)
            v.append(float(np.r_[1.0, z] @ cfg["theta"]))
    return v


def correct(o, m, cfg):
    if not o:
        return None, None, "sin base", 0.0
    if not m["valid"]:
        return o, o, "base", 0.0
    cs = options(o, m)
    scores = gains(o, m, cs, cfg["models"])
    j = int(np.argmax(scores))
    if scores[j] <= cfg["minGain"]:
        j = 0
    selected = ([o["t"]] + cs)[j]
    if j and (1 if selected >= 8 else -1) != o["side"]:
        raise ValueError("Cambió de lado")
    return dict(o, t=cs[0]), dict(o, t=selected), ("base", *OPTIONS)[j], scores[j]


def load(tag):
    assert tag in (*DEVELOP, "cal", "prevcal")
    return json.loads((B / f"medidas-{tag}.json").read_text())


def choose():
    rr = [
        r
        for tag in DEVELOP
        for r in load(tag)
        if r["base"]
        and r["m"]["valid"]
        and r["T"]
        and r["base"]["at"] >= r["start"] + r["T"] - 1e-7
    ]
    for r in rr:
        r["options"] = options(r["base"], r["m"])
    ids = sorted({r["seed"] for r in rr})
    fold = {k: i % 5 for i, k in enumerate(np.random.default_rng(356).permutation(ids))}
    table = []
    for ridge in (25, 90, 320):
        held = []
        for i in range(5):
            models = fit([r for r in rr if fold[r["seed"]] != i], ridge)
            for r in rr:
                if fold[r["seed"]] == i:
                    held.append((r, gains(r["base"], r["m"], r["options"], models)))
        for cut in (0.02, 0.12, 0.25):
            stats = []
            for r, v in held:
                j = 0 if max(v) <= cut else int(np.argmax(v))
                t = r["T"]
                c = [r["base"]["t"], *r["options"]][j]
                stats.append(
                    [
                        cost(c, t) * (1 + 0.5 * (t >= 6)),
                        abs(c - t),
                        float(abs(c - t) < 0.5 and (c >= 8) == (t >= 8)),
                        j > 0,
                    ]
                )
            table.append(
                {
                    "ridge": ridge,
                    "minGain": cut,
                    "loss": float(np.mean(stats, 0)[0]),
                    "mae": float(np.mean(stats, 0)[1]),
                    "hits": int(np.sum(stats, 0)[2]),
                    "changed": int(np.sum(stats, 0)[3]),
                }
            )
    best = min(table, key=lambda a: a["loss"])
    return dict(
        **best,
        models=fit(rr, best["ridge"]),
        folds=table,
        hands=len(ids),
        examples=len(rr),
    )


if __name__ == "__main__":
    obj = choose()
    print(obj["examples"], obj["ridge"], obj["minGain"])
    PARAM.write_text(json.dumps(obj, indent=2) + "\n")
