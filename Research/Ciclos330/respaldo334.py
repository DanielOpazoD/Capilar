"""Candidato 334R posterior al primer examen. Entrenar únicamente con el archivo previo."""

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

from informe335 import CLOCK, FRESH, MODELS, SIGNALS, compare, summary

ROOT = Path(__file__).resolve().parent
PARAM = ROOT / "Respaldo334.json"


def rows(name, history=False):
    with (ROOT / name).open() as f:
        for r in csv.DictReader(f):
            if history and r["serie"] in FRESH:
                continue
            for k in ("T", "start", "side", *SIGNALS):
                r[k] = float(r[k]) if r[k] else None
            for k in MODELS:
                r[k] = {
                    j: float(r[k + "_" + j]) for j in CLOCK if r[k + "_" + j]
                } or None
            yield r


def vector(r):
    obs = r.get("obs", r)
    t = r["334"]["t90"]
    return [
        t - 8,
        abs(t - 8),
        obs["risk8"],
        obs["p8"],
        obs["sd"],
        obs["event"],
        obs["trend"],
        obs["sign"],
        obs["diffuse"],
        *[
            obs[k] - t
            for k in ("clock", "ordinal", "density", "hard", "baseNet", "upper")
        ],
        float(r["244"] is None),
    ]


def fit(store):
    # La unidad de peso es una mano en una franja de medio segundo.
    changes = [r for r in store if r["334"] and not r["244"]]
    unsafe = [r for r in changes if not compare(r, "334")[0] < 1]
    barrier = max(r["p"] for r in unsafe)
    data = [
        r
        for r in store
        if r["334"]
        and r["T"]
        and 6.2 <= r["334"]["t90"]
        and compare(r, "334")[0] < 1
        and r["clock"] > 0
    ]
    spans = Counter((int(r["T"] * 2), r["seed"]) for r in data)
    counts = Counter(span for span, _ in spans)
    weights = np.array(
        [
            1 / spans[int(r["T"] * 2), r["seed"]] / max(48, counts[int(r["T"] * 2)])
            for r in data
        ]
    )
    weights /= weights.mean()
    x = np.array([vector(r) for r in data])
    y = np.array([r["T"] - r["334"]["t90"] for r in data])
    mu = x.mean(0)
    sd = x.std(0).clip(0.03)
    m = np.column_stack([np.ones(len(data)), ((x - mu) / sd).clip(-3, 3)])
    w = np.zeros(m.shape[1])
    for _ in range(16):
        v = weights * 0.22 / np.maximum(0.22, abs(y - m @ w))
        w = np.linalg.solve(
            (m.T * v) @ m + np.diag([0] + [100] * (len(w) - 1)), m.T @ (v * y)
        )
    return {
        "n": len(data),
        "hands": len({r["seed"] for r in data}),
        "admissions": len(changes),
        "unsafe": len(unsafe),
        "barrier": barrier,
        "mean": mu.tolist(),
        "std": sd.tolist(),
        "coeff": w.tolist(),
    }


def apply(r, cfg):
    # Funciona con una sola predicción. No consulta metadatos, pares ni fechas programadas.
    result = dict(r)
    ev = r["334"]
    if not ev:
        return result
    o = r.get("obs", r)
    if not r["244"] and o["p"] <= cfg["barrier"]:
        result.update({"334": None, "side": None, "route": "respaldo"})
        return result
    t = ev["t90"]
    if 6.2 <= t < 8 and o["clock"] > 0 and o["p"] > cfg["barrier"]:
        features = ((np.array(vector(r)) - cfg["mean"]) / cfg["std"]).clip(-3, 3)
        a = cfg["coeff"]
        t = t + 0.65 * float(np.clip(a[0] + features @ a[1:], -0.22, 0.22))
    result["334"] = {**ev, "t90": t, "lo": min(ev["lo"], t), "hi": max(ev["hi"], t)}
    side = (
        1
        if t >= 8 and o["p8"] >= 0.5
        else -1
        if t < 8 and (t < 6.25 or o["p8"] <= 0.5)
        else 0
    )
    if not side:
        result["334"]["lo"] = min(result["334"]["lo"], 8)
        result["334"]["hi"] = max(result["334"]["hi"], 8)
    result["side"] = side
    return result


def report(dataset, cfg):
    new = [apply(r, cfg) for r in dataset]
    z = {k: summary(dataset, k) for k in ("244", "334")}
    z["334R"] = summary(new, "334")
    z["addedFP"] = sum(
        int(compare(b, "334")[1] and not compare(a, "244")[1])
        for a, b in zip(dataset, new, strict=True)
    )
    z["addedLarge"] = sum(
        int(compare(b, "334")[0] >= 1 and not compare(a, "244")[0] >= 1)
        for a, b in zip(dataset, new, strict=True)
    )
    return z


if __name__ == "__main__":
    data = list(rows("Tomas335.csv", True))
    assert len(data) == 50400
    config = fit(data)
    print(config["barrier"], config["n"], config["hands"])
    PARAM.write_text(json.dumps(config, indent=2, allow_nan=False) + "\n")
    s = report(data, config)
    for k in ("244", "334", "334R"):
        print(
            k,
            {
                t: s[k][t]
                for t in [
                    "valid",
                    "hit",
                    "fp",
                    "mae",
                    "large",
                    "joint",
                    "under",
                    "over",
                ]
            },
        )
    print(s["addedFP"], s["addedLarge"])
