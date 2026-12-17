"""Evaluar el banco de contacto tras haber generado todos los MP4."""

import csv

import numpy as np

from banco65 import KINDS
from datos65 import HERE, OUT, save
from leer65 import decode_bank, score, stats
from sombra65 import NAME, SEEDS, SHADOW


def evaluate():
    data, out, *_ = decode_bank(NAME)
    report = dict(
        hands=len(SEEDS),
        files=len(data),
        levels=SHADOW,
        inverse=max(r["inverse"] for r in data),
        gloveHands=len({r["seed"] for r in data if r["glove"]}),
        metrics={},
    )
    by = {}
    table = []
    for r, e in zip(data, out, strict=True):
        m = score(r, e)
        by[r["arm"], r["seed"], r["case"]] = (r, m)
        table.append(
            dict(
                **{
                    k: r[k]
                    for k in (
                        "seed",
                        "arm",
                        "case",
                        "condition",
                        "glove",
                        "start",
                        "T",
                        "key",
                        "sha",
                        "curve",
                        "reason",
                    )
                },
                **m,
            )
        )
    assert len(by) == len(data)
    with (OUT / "Lecturas-sombra.csv").open("w", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    samples = [(i, k) for i in SEEDS for k in KINDS]
    for arm in SHADOW:
        obs = [by[arm, i, k] for i, k in samples]
        pairs = [(by["suave", i, k][1], by[arm, i, k][1]) for i, k in samples]
        diff = [abs(a["seconds"] - b["seconds"]) for a, b in pairs if a["valid"] and b["valid"]]
        v = dict(
            total=stats(obs),
            fpNull=sum(a["fp"] for r, a in obs if r["case"] == "nulo"),
            fpStalled=sum(a["fp"] for r, a in obs if r["case"] == "detenido"),
            fpNew=sum(not a["fp"] and b["fp"] for a, b in pairs),
            fpLost=sum(a["fp"] and not b["fp"] for a, b in pairs),
            both=len(diff),
            over=sum(x >= 0.5 for x in diff),
            maxChange=max(diff, default=None),
        )
        marks = [r["marker"] for r, m in obs if r["marker"]]
        for group in ["pressed", "open"]:
            x = [m[group] for m in marks]
            v[group] = dict(
                n=len(x),
                displaced=sum(a["displaced"] > a["samples"] / 2 for a in x),
                closer=sum(a["closer"] > a["samples"] / 2 for a in x),
                visible=sum(a["visible"] > a["samples"] / 2 for a in x),
                strength=np.percentile([a["contrast"] for a in x], [10, 50, 90, 100]).tolist(),
            )
        report["metrics"][arm] = v
    assert len({v["pressed"]["n"] for v in report["metrics"].values()}) == 1
    save(HERE / "Sombras.json", report)
    print(report)


if __name__ == "__main__":
    evaluate()
