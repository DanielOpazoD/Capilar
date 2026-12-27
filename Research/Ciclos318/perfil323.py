"""Auditar los relojes en todos los perfiles utilizables, incluso cuando el lector se abstiene."""

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos318"
TABLE = HERE / "Perfiles323.csv"
BANKS = ("examen", "confirmacion", "frontera")


def measure(bank):
    from senal315 import predict as prior

    from sello322 import verify
    from senal321 import predict

    verify()
    path = WORK / "lectura" / bank / "entradas/Aestres.npz"
    with np.load(path, allow_pickle=False) as f:
        ids = np.flatnonzero(f["geom"])
        x = f["profile"][ids]
    a = prior(x)
    b = predict(x)
    data = json.loads(path.with_suffix(".json").read_text())
    where = {k: i for i, k in enumerate(ids)}
    rows = []
    for row in data:
        if row["index"] not in where:
            continue
        j = where[row["index"]]
        record = {"bank": bank, "key": row["key"], "seed": row["seed"], "T": row["T"]}
        for name, z in [
            ("316", a),
            *[(str(i), b[:, 2 * i : 2 * i + 2]) for i in range(4)],
            ("322", b[:, 2:]),
        ]:
            record["t" + name] = float(np.median(z[j, :, 1]))
            record["p" + name] = float(z[j, :, 0].mean())
        rows.append(record)
    assert len(rows) == len(x)
    verify()
    (WORK / (bank + "-perfiles.json")).write_text(json.dumps(rows, allow_nan=False))
    print(bank, len(rows))


def merge():
    rows = [
        r
        for name in BANKS
        for r in json.loads((WORK / (name + "-perfiles.json")).read_text())
    ]
    with TABLE.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def stats(rows, k):
    active = [r for r in rows if r["T"]]
    t = np.array([float(r["T"]) for r in active])
    estimate = np.array([float(r["t" + k]) for r in active])
    late = (t >= 7.5) & (t < 8)
    err = estimate - t
    controls = [r for r in rows if not r["T"]]
    return {
        "n": len(t),
        "controls": len(controls),
        "mae": float(abs(err).mean()),
        "hit": int((abs(err) < 0.5).sum()),
        "bias": float(err.mean()),
        "late": int(late.sum()),
        "lateBias": float(err[late].mean()),
        "highNeg": sum(float(r["p" + k]) > 0.95 for r in controls),
        "large": int((abs(err) >= 1).sum()),
    }


def audit():
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r["key"] for r in rows})
    out = {}
    for name, index in [("primary", BANKS[:2]), ("boundary", BANKS[2:])]:
        subset = [r for r in rows if r["bank"] in index]
        out[name] = {k: stats(subset, k) for k in ("316", "0", "1", "2", "3", "322")}
        print(name, out[name]["316"], out[name]["322"])
    (HERE / "Perfiles323.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "--serie" in sys.argv:
        assert sys.argv[-1] in BANKS
        measure(sys.argv[-1])
    else:
        if "--juntar" in sys.argv:
            merge()
        audit()
