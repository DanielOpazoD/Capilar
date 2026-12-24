"""Comprobar la predicción del daño después de inferir cada película en aislamiento."""

import json
import numpy as np
from datos476 import WORK, HERE, distortion
from diagnostico470 import stats
from collections import defaultdict


def regions(rows, x):
    ref = {r["pair"]: v for r, v in zip(rows, x, strict=True) if r["crf"] == 0}
    parts = defaultdict(list)
    for r, v in zip(rows, x, strict=True):
        true = distortion(v, ref[r["pair"]])
        pred = np.array([z if z is not None else -1.0 for z in r["long"]["regional"]])
        ok = (true >= 0) & (pred >= 0)
        if ok.sum() < 5:
            continue
        p, t = pred[ok], true[ok]
        n = max(1, len(p) // 4)
        idx = np.argsort(p)
        parts[r["crf"]].append(
            [
                p.mean(),
                t.mean(),
                np.abs(p - t).mean(),
                t[idx[:n]].mean(),
                t[idx[-n:]].mean(),
            ]
        )
    out = {}
    for crf, v in parts.items():
        a = np.array(v)
        out[str(crf)] = dict(
            zip(("predicted", "actual", "mae", "lowest", "highest"), a.mean(0).tolist())
        )
        out[str(crf)].update(
            n=len(a),
            correlation=float(np.corrcoef(a[:, :2].T)[0, 1])
            if a[:, 1].std() > 0
            else None,
        )
    return out


def diagnostic(rows):
    x = np.concatenate(
        [np.load(WORK / f"patch478{tag}.npy") for tag in ("examen", "replica")]
    )
    result = dict(damage=regions(rows, x))
    ok = [r for r in rows if r["valid"] and r["long"]["support"] >= 0.5]
    for task, sub in [
        ("event", [r for r in ok if r["case"] != "nula"]),
        ("late", [r for r in ok if r["T"]]),
        ("near", [r for r in ok if r["T"] and r["T"] >= 7]),
    ]:
        d = result[task] = {}
        y = [bool(r["T"]) if task == "event" else r["T"] >= 8 for r in sub]
        for k in ["base", "pairs", "slow", "joint"]:
            d[k] = stats(
                y, [r["long"][k + ("" if task == "event" else "Late")] for r in sub]
            )
        for k in ["deep", "spatial", "long"]:
            d[k] = stats(
                y,
                [
                    r[k][
                        "cross"
                        if k == "deep" and task == "event"
                        else "event"
                        if task == "event"
                        else "late"
                    ]
                    for r in sub
                ],
            )
    (HERE / "Diagnostico476.json").write_text(
        json.dumps(result, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    diagnostic(
        list(map(json.loads, (HERE / "Evaluacion478.jsonl").read_text().splitlines()))
    )
