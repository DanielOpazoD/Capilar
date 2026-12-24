"""Evaluación en manos completas. La categoría prolongada jamás recibe segundos inventados."""

import json
from collections import Counter
import numpy as np
from datos476 import HERE
from metricas448 import mark
from metricas460 import compare
from metricas472 import groups

PRIOR = ("448", "454", "460", "466", "466S", "472R")
ABLATIONS = dict(
    sinContacto="contact",
    sinInicial="hidden",
    sinGarantiaOptica="optical",
    sinRed="network",
    sinRescate="expand",
)
METHODS = (*PRIOR, "478", *ABLATIONS)


def stats(rows, name, reference="472R"):
    d = compare(rows, name, reference)
    old, new = 0, 0
    for r in rows:
        a, b = mark(r, r[name]), mark(r, r[reference])
        old += int(b["correctLong"] > a["correctLong"])
        new += int(a["correctLong"] > b["correctLong"])
    n = sum(1 for r in rows if r[name] and r[name]["side"] == 1)
    d.update(
        new_long=new,
        lost_long=old,
        claims=n,
        ppv=d["correctLong"] / n if n else None,
        sensitivity=d["correctLong"] / d["prolonged"] if d.get("prolonged") else None,
    )
    return d


def bootstrap(rows):
    rng = np.random.default_rng(478)
    sums = 0
    for tag in ("examen", "replica"):
        cluster = []
        for seed in sorted({r["seed"] for r in rows if r["tag"] == tag}):
            sub = [r for r in rows if r["seed"] == seed]

            def vec(name):
                summary = stats(sub, name)
                return [
                    summary[k]
                    for k in (
                        "correctLong",
                        "claims",
                        "hit",
                        "useful",
                        "fp",
                        "wrong",
                        "point",
                    )
                ]

            cluster.append([vec("478"), vec("472R")])
        mat = np.asarray(cluster)
        sums += mat[rng.integers(len(mat), size=(10000, len(mat)))].sum(1)
    diff = sums[:, 0] - sums[:, 1]
    intervals = dict(
        zip(
            ("correctLong", "claims", "hit", "useful", "fp", "wrong", "point"),
            np.percentile(diff, [2.5, 97.5], axis=0).T.tolist(),
        )
    )
    nz = sums[:, :, 1].min(1) > 0
    rates = sums[nz, :, 0] / sums[nz, :, 1]
    intervals["ppv"] = (
        np.percentile(rates[:, 0] - rates[:, 1], [2.5, 97.5]).tolist()
        if len(rates)
        else None
    )
    intervals["validPPV"] = int(nz.sum())
    return intervals


def partition(rows):
    parts = groups(rows)
    for name, l, h in [("cerca", 8, 8.5), ("muyLargo", 8.5, 10)]:
        parts[name] = [r for r in rows if l <= (r["T"] or 0) < h]
    for tag in ("examen", "replica"):
        parts[tag + "Largos"] = [
            r for r in rows if r["tag"] == tag and (r["T"] or 0) >= 8
        ]
    return parts


def main(rows):
    assert len(rows) == 432 and len({r["seed"] for r in rows}) == 48
    d = {k: {m: stats(v, m) for m in METHODS} for k, v in partition(rows).items()}
    d["safety"] = {m: stats(rows, "478", m) for m in PRIOR}
    d["intervals"] = bootstrap(rows)
    d["longReasons"] = dict(Counter(r["reason"] for r in rows if (r["T"] or 0) >= 8))
    d["warnings"] = [
        {
            k: r[k]
            for k in (
                "key",
                "T",
                "tag",
                "crf",
                "case",
                "limit",
                "seed",
                "460",
                "472R",
                "478",
                "reason",
            )
        }
        for r in rows
        if any(mark(r, r["478"])[k] for k in ["fp", "wrong"])
        or (bool(r["478"]) != bool(r["472R"]))
        or (r["478"] and r["472R"] and r["478"]["side"] != r["472R"]["side"])
    ]
    a = d["total"]["478"]

    def meets(b):
        return (
            a["correctLong"] > b["correctLong"]
            and (a["ppv"] or 0) >= (b["ppv"] or 0)
            and a["hit"] >= b["hit"]
            and a["point"] >= b["point"]
            and a["mae"] is not None
            and b["mae"] is not None
            and a["mae"] <= b["mae"]
        )

    d["promote"] = (
        all(meets(d["total"][m]) for m in ["472R", "460"])
        and all(not v["new_fp"] and not v["new_wrong"] for v in d["safety"].values())
        and all(
            d["tag" + t]["478"]["useful"] >= d["tag" + t]["472R"]["useful"]
            for t in ("examen", "replica")
        )
    )
    (HERE / "Resultados478.json").write_text(
        json.dumps(d, allow_nan=False, indent=2) + "\n"
    )
    for k in (
        "total",
        "tagexamen",
        "tagreplica",
        "crf0",
        "crf18",
        "crf28",
        "cerca",
        "muyLargo",
    ):
        print(
            k,
            [
                (
                    m,
                    v["correctLong"],
                    v["claims"],
                    v["fp"],
                    v["wrong"],
                    v["point"],
                    v["hit"],
                    round(v["mae"] or 0, 3),
                )
                for m, v in d[k].items()
                if m in ("460", "472R", "478")
            ],
        )
    print("promover", d["promote"])


if __name__ == "__main__":
    main(list(map(json.loads, (HERE / "Evaluacion478.jsonl").read_text().splitlines())))
