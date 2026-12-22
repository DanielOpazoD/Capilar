"""Descomponer la mejora en los mismos videos y en nuevas lecturas."""

import json

import numpy as np

from informe335 import compare, row_stats
from respaldo334 import PARAM, ROOT, apply, rows


def common(dataset, cfg):
    same = []
    gained = []
    lost = []
    groups = {"early": [], "late": []}
    for r in dataset:
        if r["T"] is None:
            continue
        w = apply(r, cfg)
        groups["early" if r["T"] < 8 else "late"].append(w)
        a, b = compare(r, "244")[0], compare(w, "334")[0]
        if np.isfinite(a) and np.isfinite(b):
            same.append((a, b))
        elif np.isfinite(b):
            gained.append(b)
        elif np.isfinite(a):
            lost.append(a)
    assert (
        len({r["seed"] for r in dataset})
        == len(groups["early"]) + len(groups["late"])
        == 96
    )
    s = np.array(same)
    delta = s[:, 1] - s[:, 0]
    rng = np.random.default_rng(334335)
    d = rng.choice(delta, size=(20000, len(delta))).mean(1)
    matched = [
        (r["T"], r["334"]["t90"])
        for q in groups.values()
        for r in q
        if np.isfinite(compare(r, "334")[0])
    ]
    actual, predicted = np.asarray(matched).T
    out = {
        "constant8Mae": float(np.abs(actual - 8).mean()),
        "bias": float((predicted - actual).mean()),
        "constant8Hits": int((np.abs(actual - 8) < 0.5).sum()),
        "constant8Side": int((actual >= 8).sum()),
        "shared": len(s),
        "mae": s.mean(0).tolist(),
        "matchedDelta": float(delta.mean()),
        "bounds": np.quantile(d, [0.025, 0.975]).tolist(),
        "sharedHit": (s < 0.5).sum(0).tolist(),
        "gain": len(gained),
        "gainHit": int(np.sum(np.array(gained) < 0.5)),
        "gainMae": float(np.mean(gained)) if gained else None,
        "lost": len(lost),
    }
    for k, q in groups.items():
        out[k] = {}
        for engine in ["244", "334"]:
            stats = np.stack([row_stats(r, engine) for r in q]).sum(0)
            out[k]["334R" if engine == "334" else "244"] = {
                t: int(stats[i])
                for i, t in enumerate(
                    ["total", "read", "hit", "sum", "definite", "side", "joint"]
                )
                if t != "sum"
            }
    return out


if __name__ == "__main__":
    data = list(rows("TomasReplica.csv"))
    cfg = json.loads(PARAM.read_text())
    result = {
        k: common([r for r in data if r["format"] == k], cfg) for k in ["rgb", "mp4"]
    }
    for k, v in result.items():
        print(k, v)
    (ROOT / "Balance335.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
