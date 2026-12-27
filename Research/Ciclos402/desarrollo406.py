"""Desarrollo abierto. Las etiquetas solo se leen fuera del motor."""

import json
from collections import Counter

import numpy as np

from datos402 import HERE, V
from metricas406 import READERS, mark, summarize
from motor406 import policy


def cases(screen=False):
    rows = json.loads((V / "previos.json").read_text())
    previous = json.loads((V / "previas.json").read_text())
    start = 6944 if screen else 0
    from informacion405 import context

    x = np.load(V / "features.npy", mmap_mode="r")
    ctx = context(x[start:])
    with (V / ("screen.jsonl" if screen else "dev.jsonl")).open() as stream:
        for r, w, line, c in zip(
            rows[start:], previous[start:], stream, ctx, strict=True
        ):
            yield r, w, json.loads(line), c


def trial(r, w, new, q):
    out, reason, _ = policy(w, r["m"], r["f"], new, q)
    row = {
        "T": r["T"],
        "seed": r["seed"],
        "valid": r["m"]["valid"],
        "start": r["start"],
        "decision": reason,
    }
    for k in READERS:
        v = out[k]
        for j in ("side", "t", "at"):
            row[k + "_" + j] = str(v[j]) if v and v[j] is not None else ""
    row["stats"] = {k: mark(row, k) for k in READERS}
    return row


def main():
    rr = [trial(*item) for item in cases()]
    report = {}
    for label, rows in [
        ("all", rr),
        ("400", rr[8744:]),
        ("outside", [r for r in rr if r["T"] and not 7 <= r["T"] <= 8.5]),
    ]:
        z = summarize(rows)
        report[label] = z
        for k in ("anterior", "referencia", "final"):
            t = z["target"][k]
            a = z["all"][k]
            l = z["late"][k]
            print(
                label,
                k,
                t["valid"],
                t["joint"],
                round(t["mae"] or 0, 3),
                l["long"],
                l["under"],
                a["fp"],
                a["useful"],
            )
        print(Counter(r["decision"] for r in rows))
        for k in ("anterior", "referencia"):
            print(
                "Nuevos",
                k,
                [z["changes"]["all"][k]["plus_" + j] for j in ("fp", "under", "over")],
            )
    (HERE / "Desarrollo406.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
