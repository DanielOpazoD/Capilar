"""Contrastar las señales con observaciones pareadas, sin cambiar ninguna decisión."""

import json
import numpy as np
from scipy.stats import spearmanr
from datos464 import HERE, WORK, deviation, ambiguity


def auc(z, y):
    y = np.asarray(y, bool)
    z = np.asarray(z)
    if y.all() or not y.any():
        return None
    d = z[y, None] - z[~y][None, :]
    return float(np.mean((d > 0) + 0.5 * (d == 0)))


def main(rows):
    lookup = {r["key"]: r for r in rows}
    matrices = {}
    for tag in ("examen", "replica"):
        f = WORK / ("466" + tag)
        matrices.update(
            {
                r["key"]: x
                for r, x in zip(
                    json.loads(f.with_suffix(".json").read_text()),
                    np.load(f.with_suffix(".npy")),
                    strict=True,
                )
            }
        )
    assert lookup.keys() == matrices.keys()
    rgb = {r["pair"]: r for r in rows if r["crf"] == 0}
    pairs = json.loads((HERE / "Colisiones466.json").read_text())["pairs"]
    assert len(pairs) == 144
    out = {}
    for c in (0, 18, 28, None):
        data = [r for r in rows if r["valid"] and (c is None or c == r["crf"])]
        group = out["todos" if c is None else str(c)] = dict(n=len(data))
        for name in ("gpu", "deep", "shape", "base", "signal", "margin", "joint"):

            def value(r):
                if name == "shape":
                    return r["shape"]["event"]
                if name in ("deep", "gpu"):
                    return r[name]["cross"]
                return r["deep"][name]

            rr = [r for r in data if r["case"] != "nula"]
            p = np.array([value(r) for r in rr])
            y = np.array([bool(r["T"]) for r in rr])
            group[name] = dict(auc=auc(p, y), brier=float(np.mean((p - y) ** 2)))
        compressed = [r for r in data if r["crf"] and rgb[r["pair"]]["valid"]]
        if compressed:
            target = np.array(
                [
                    deviation(matrices[r["key"]], matrices[rgb[r["pair"]]["key"]])
                    for r in compressed
                ]
            )
            group["distortion"] = dict(n=len(target), observed=float(target.mean()))
            for m in ("gpu", "deep"):
                p = np.array([r[m]["error"] for r in compressed])
                group["distortion"][m] = dict(
                    mean=float(p.mean()),
                    mae=float(np.abs(p - target).mean()),
                    spearman=float(spearmanr(p, target).statistic),
                )
        valid = [
            p
            for p in pairs
            if (c is None or p["crf"] == c)
            and all(lookup[p[k]]["valid"] for k in ("key", "control"))
        ]
        y = np.array([p["firstFrame"] is None for p in valid])
        amb = np.array(
            [ambiguity(matrices[p["key"]], matrices[p["control"]]) for p in valid]
        )
        group["pairs"] = dict(n=len(valid), erased=int(y.sum()))
        for name, k in [("gpu", "loss"), ("deep", "loss"), ("deep", "ambiguity")]:
            z = np.array(
                [
                    np.mean([lookup[p[q]][name][k] for q in ("key", "control")])
                    for p in valid
                ]
            )
            group["pairs"][name + k] = dict(
                aucErasure=auc(z, y), rank=float(spearmanr(z, amb).statistic)
            )
    (HERE / "Diagnostico464.json").write_text(
        json.dumps(out, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main(list(map(json.loads, (HERE / "Evaluacion466.jsonl").read_text().splitlines())))
