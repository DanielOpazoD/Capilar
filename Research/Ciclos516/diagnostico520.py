"""Análisis exploratorio de las predicciones conservadas. Sin selección de reglas."""

import json
import numpy as np
from rutas520 import HERE
from metricas520 import type_error


def run():
    rows = list(
        map(json.loads, (HERE / "Evaluacion520.jsonl").read_text().splitlines())
    )
    hands = sorted(set(r["seed"] for r in rows))
    rng = np.random.default_rng(520)
    out = {}
    for name, take in [
        ("total", lambda r: True),
        ("RGB", lambda r: r["crf"] == 0),
        ("H264", lambda r: r["crf"] != 0),
    ]:
        sub = [r for r in rows if take(r) and 7 <= (r["T"] or 0) <= 8.5 and r["valid"]]
        diff = []
        for h in hands:
            block = [r for r in sub if r["seed"] == h]
            if not block:
                continue

            def effects(r):
                a = r["geo"]["arms"]
                t = r["T"]
                y = np.array([abs(p[3] - t) for p in a])
                return [
                    abs(r["geo"]["point"] - t) - abs(r["seq"]["point"] - t),
                    (y[1] + y[3] - y[0] - y[2]) / 2,
                    (y[2] + y[3] - y[0] - y[1]) / 2,
                    (y[3] - y[2]) - (y[1] - y[0]),
                ]

            diff.append(np.mean([effects(r) for r in block], axis=0))
        d = np.array(diff)
        sample = d[rng.integers(len(d), size=(10000, len(d)))].mean(1)
        out[name] = dict(
            n=len(sub),
            hands=len(diff),
            **{
                k: dict(
                    seconds=float(d[:, i].mean()),
                    ci95=np.percentile(sample[:, i], [2.5, 97.5]).tolist(),
                )
                for i, k in enumerate(
                    ["geoMinusSeq", "attention", "restoration", "interaction"]
                )
            },
        )
    shifts = []
    for r in rows:
        if r["496"] == r["520"]:
            continue
        peers = [q for q in rows if q["seed"] == r["seed"] and q["case"] == r["case"]]
        shifts.append(
            dict(
                seed=r["seed"],
                crf=r["crf"],
                T=r["T"],
                case=r["case"],
                error=type_error(r, "520"),
                reason=r["reason520"],
                zonesConfirmed=r["zones"]["confirmed"],
                regional=r["soloNuevas"],
                views={str(q["crf"]): q["520"] for q in peers},
            )
        )
    w = []
    for r in rows:
        x = np.array(r["geo"]["weights"])
        if np.count_nonzero(x) == 25 and r["visible"]["complete"]:
            p = x / x.sum()
            w.append([1 / (p @ p), p.max()])
    out["fullSupport"] = (
        dict(
            n=len(w),
            medianEffective=float(np.median(w, axis=0)[0]),
            medianMax=float(np.median(w, axis=0)[1]),
        )
        if w
        else None
    )
    out["changes"] = shifts
    (HERE / "Diagnostico520.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
