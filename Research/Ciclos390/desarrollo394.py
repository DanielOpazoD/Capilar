"""Resumen sobre datos abiertos y cambiables antes de la evaluación ciega."""

import json

import numpy as np

from datos393 import HERE, Z
from inferir393 import FILE
from inferir393 import summarize as neural
from metricas394 import READERS, mark, summarize
from motor394 import alternatives, policy


def features():
    logits = np.load(Z / "logits.npy", mmap_mode="r")
    cal = json.loads(FILE.read_text())
    with (Z / "dev.jsonl").open("w") as f:
        for j in range(0, logits.shape[1], 256):
            pred = alternatives(neural(logits[:, j : j + 256], cal))
            for row in pred:
                for a in row.values():
                    for k in ("density", "trace", "d"):
                        del a[k]
                    for k in ("density", "fit", "stalled", "mix"):
                        del a["trajectory"][k]
                f.write(json.dumps(row, allow_nan=False) + "\n")


def cases():
    rows = json.loads((Z / "previos.json").read_text())
    prev = json.loads((Z / "previas.json").read_text())
    with (Z / "dev.jsonl").open() as f:
        for r, w, x in zip(rows, prev, f, strict=True):
            yield r, w["old"], json.loads(x)


def analyze():
    rows = []
    for r, w, x in cases():
        decisions, why = policy(w, r["m"], r["p"], r["e"], r["f"], x)
        row = {
            "T": r["T"],
            "start": r["start"],
            "decision": why,
            "seed": r["seed"],
            "valid": r["m"]["valid"],
        }
        for k, v in decisions.items():
            for field in ("side", "t", "at"):
                a = v[field] if v else None
                row[k + "_" + field] = "" if a is None else str(a)
        row["stats"] = {k: mark(row, k) for k in READERS}
        rows.append(row)
    report = {}
    for name, rr in (
        ("todos", rows),
        ("anteriores", rows[:6944]),
        ("ultimo", rows[6944:]),
        ("calibracion", [rows[i] for i in np.load(Z / "calibra.npy")]),
    ):
        s = summarize(rr)
        report[name] = s
        print(name)
        for k in ("anterior", "ultima", "sinFisica", "final"):
            a = s["target"][k]
            b = s["all"][k]
            print(
                k,
                a["valid"],
                a["joint"],
                round(a["mae"] or 0, 3),
                b["fp"],
                b["under"],
                b["over"],
                b["useful"],
            )
        print(
            "nuevos riesgos vs cada referencia",
            [
                (k, v["plus_fp"], v["plus_under"], v["plus_over"])
                for k, v in s["changes"]["all"].items()
            ],
        )
    (HERE / "Desarrollo394.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    import sys

    if "prepare" in sys.argv:
        features()
    else:
        analyze()
