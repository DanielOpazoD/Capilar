"""Corrección temporal parcial con pérdidas robustas y estimaciones fuera de banco."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FILE = HERE / "Reloj429.json"


def signals(m, prev, a, fixed, use_anchor=True):
    middle = a["median"]
    return np.array(
        [
            middle,
            prev["median"] - middle,
            prev["before"] - middle,
            a["before"] - middle,
            a["anchored"] - middle,
            a["p8"],
            a["double"],
            a["spread"],
            a["gap8"],
            a["gapSD"],
            a["weakEvent"],
            a["zoneVote"],
            a["clockEffect"],
            m["clock"] - middle,
            m["t"] - middle,
            m["directa"] - middle,
            m["quality"],
            m["actual"],
            m["floor"],
            m["sigma"],
            m["step"],
            m["speed"],
            m["bend"],
            m["rising"],
            m["activity"],
            m["central"] - m["edge"],
            m["blue"] - m["green"],
            m["slope"],
            m["referenceNoise"],
            *([np.clip(fixed - middle, -1.5, 1.5)] if use_anchor else []),
        ],
        dtype=float,
    )


def design(x, center, scale):
    z = ((x - center) / scale).clip(-3, 3)
    u = x[..., 6, None]
    return np.concatenate([np.ones_like(u), z, (2 * u - 1) * z], axis=-1)


def fit(x, y, ridge):
    center = x.mean(0)
    scale = x.std(0).clip(0.01)
    h = design(x, center, scale)
    reg = np.eye(h.shape[1]) * ridge
    reg[0, 0] = 1
    weights = np.zeros(h.shape[1])
    for _ in range(12):
        w = 1 / np.hypot(1, (h @ weights - y) / 0.32)
        mat = h.T * w
        weights = np.linalg.solve(mat @ h + reg, mat @ y)
    return [v.tolist() for v in (center, scale, weights)]


def apply(x, params):
    center, scale, w = map(np.asarray, params)
    return x[..., 0] + design(x, center, scale) @ w


@lru_cache
def load():
    return json.loads(FILE.read_text())["model"]


def estimate(m, prev, a, fixed, enabled=True):
    x = signals(m, prev, a, fixed, enabled)
    return float(apply(x, load()["aux" if enabled else "solo"]))


def main():
    from datos426 import ZZ

    data = list(map(json.loads, (ZZ / "dev.jsonl").open()))
    fixed = np.load(ZZ / "fixed-oof.npy")
    report = {"model": {}, "heldOut": {}}
    for key, use in [("aux", True), ("solo", False)]:
        ids = np.array([i for i, r in enumerate(data) if r[1]["valid"]])
        x = np.stack(
            [signals(data[i][1], data[i][5], data[i][7], fixed[i], use) for i in ids]
        )
        t = np.array([data[i][0] or 0 for i in ids])
        prior = np.asarray([(data[i][4]["final"] or {}).get("t") or 0 for i in ids])
        assert np.isfinite(x).all()
        for style in ["before", "all"]:
            train = (t > 0) & ((t < 8) if style == "before" else True)
            for ridge in [20, 100, 400]:
                out = np.empty(len(x))
                for j in range(5):
                    test = ids // 960 == j
                    sel = train & ~test
                    out[test] = apply(x[test], fit(x[sel], t[sel] - x[sel, 0], ridge))
                desc = f"{key}_{style}_{ridge}"
                report["heldOut"][desc] = {}
                for alpha in [0, 0.25, 0.5, 0.75, 1]:
                    estimate = prior + alpha * np.clip(out - prior, -0.85, 0.85)
                    metrics = []
                    for k, cond in [
                        ("slow", (t >= 6) & (t < 8)),
                        ("six", (t >= 6) & (t < 7)),
                        ("seven", (t >= 7) & (t < 8)),
                        ("fast", t < 6),
                        ("424", (ids >= 3840) & (t >= 6) & (t < 8)),
                    ]:
                        mask = cond & (t > 0) & (prior > 0)
                        delta = abs(t[mask] - estimate[mask])
                        metrics.append(
                            [int((delta < 0.5).sum()), round(float(delta.mean()), 4)]
                        )
                    report["heldOut"][desc][str(alpha)] = metrics
                    if alpha == 0.5 or (alpha == 0 and desc == "aux_before_20"):
                        print(desc, alpha, *metrics)
                if style == "before" and ridge == 100:
                    arr = np.full(len(data), np.nan)
                    arr[ids] = out
                    np.save(ZZ / f"{key}-oof.npy", arr)
                    report["model"][key] = fit(x[train], t[train] - x[train, 0], ridge)
    FILE.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
