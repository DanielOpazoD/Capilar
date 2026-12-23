"""Desarrollo abierto. Incluye ejemplos ya vistos y no estima la generalización."""

import json
from collections import Counter

import numpy as np

from datos396 import HERE, U
from metricas400 import READERS, mark, summarize
from motor400 import policy, quality


def open_rows():
    rows = json.loads((U / "previos.json").read_text())
    prev = json.loads((U / "previas.json").read_text())
    sup = quality(np.load(U / "features.npy", mmap_mode="r"))
    assert len(rows) == 8744
    with (U / "dev.jsonl").open() as data:
        for r, w, s, line in zip(rows, prev, sup, data, strict=True):
            yield r, w, json.loads(line), s


def trial(r, w, new, s):
    out, why, _ = policy(w["out"], r["m"], r["p"], r["e"], r["f"], w["prior"], new, s)
    row = {
        "seed": r["seed"],
        "T": r["T"],
        "start": r["start"],
        "valid": r["m"]["valid"],
        "decision": why,
    }
    for k in READERS:
        v = out[k]
        for j in ("side", "t", "at"):
            row[k + "_" + j] = str(v[j]) if v and v[j] is not None else ""
    row["stats"] = {k: mark(row, k) for k in READERS}
    return row


def main():
    rr = [trial(*entry) for entry in open_rows()]
    reports = {}
    for g, rows in (("todo", rr), ("388", rr[6944:7784]), ("394", rr[7784:])):
        report = summarize(rows)
        reports[g] = report
        print(g, "cifras, aciertos, error, prolongados, FP, sub, sobre, útiles")
        for k in ("anterior", "referencia", "final"):
            a, b = report["target"][k], report["all"][k]
            print(
                k,
                a["valid"],
                a["joint"],
                round(a["mae"] or 0, 3),
                b["long"],
                b["fp"],
                b["under"],
                b["over"],
                b["useful"],
            )
        print(
            "nuevos vs 394",
            [
                report["changes"]["all"]["referencia"]["plus_" + j]
                for j in ("fp", "under", "over")
            ],
        )
        print(Counter(r["decision"] for r in rows))
    (HERE / "Desarrollo400.json").write_text(
        json.dumps(reports, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
