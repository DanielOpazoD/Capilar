"""Validación por campaña, ajuste del selector y calibración fuera del desarrollo."""

import json
from itertools import product

import numpy as np
from regla291 import calibrate

from desarrollo327 import data
from regla328 import CONFIG, candidate, decide, learned, predict, scale, selection


def metrics(y, t, valid):
    m = valid & np.isfinite(y)
    e = abs(y[m] - t[m])
    return {
        "n": len(e),
        "fp": int((valid & ~m).sum()),
        "hit": int((e < 0.5).sum()),
        "large": int((e >= 1).sum()),
        "under": int((m & (t < 8) & (y >= 8)).sum()),
        "slow": int((m & (y >= 6) & (y < 8)).sum()),
        "mae": float(e.mean()) if len(e) else None,
    }


def select(z, y, g):
    train = g != 167
    use = train & ~z["admitted"].astype(bool)
    t = candidate(z)
    scores = []
    for mode in range(3):
        p, q = np.zeros(len(g)), np.zeros(len(g))
        for held in (149, 155, 161):
            model = learned(z, y, train & (g != held), mode)
            a, b = predict(z, model)
            idx = g == held
            p[idx], q[idx] = a[idx], b[idx]
        scores.append((p, q))
    candidates = []
    for level in product(
        [0.50, 0.65, 0.85, 1.2],
        [0.18, 0.33, 0.55],
        [0.98, 0.995, 0.999],
        [0.18, 0.28, 0.4],
        [0.70, 0.75, 0.82, 0.90, 0.95],
    ):
        a = selection(z, *scores[-1], 2, level)[0] & use
        r = metrics(y, t, a)
        if (
            r["n"] >= 5
            and not (r["fp"] or r["large"] or r["under"])
            and r["mae"] <= 0.25
            and r["hit"] >= 0.94 * r["n"]
        ):
            candidates.append((r["slow"], r["hit"], -r["mae"], level))
    allow = bool(candidates)
    level = (
        max(candidates, key=lambda v: v[:3])[3]
        if allow
        else (0.50, 0.18, 0.999, 0.18, 0.95)
    )
    results = []
    for mode, pair in enumerate(scores):
        a = selection(z, *pair, mode, level)[0] & use
        results.append(
            {
                "mode": mode,
                "all": metrics(y, t, a),
                "held": [metrics(y, t, a & (g == j)) for j in (149, 155, 161)],
            }
        )
    print("Opciones", len(candidates), level, results)
    return {
        "model": learned(z, y, train, 2),
        "level": level,
        "allow": allow,
        "choices": len(candidates),
        "variants": results,
    }


def main():
    z, y, g, h = data()
    result = select(z, y, g)
    d = decide(z, dict(result, other=0.0, late=0.0))
    mask = (g == 167) & d["keep"] & np.isfinite(y)
    t = d["t"]
    for name, group, unit in (
        ("other", t < 5.5, np.ones(len(t))),
        ("late", t >= 5.5, scale(z)),
    ):
        r = calibrate(t, y, unit, h, mask & group)
        result[name] = r["multiplier"]
        result[name + "Calibration"] = r
        print(name, r)
    d = decide(z, result)
    result["development"] = metrics(y, t, (g != 167) & (d["route"] == "adicional"))
    print("Adiciones de desarrollo", result["development"])
    CONFIG.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
