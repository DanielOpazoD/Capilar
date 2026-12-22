"""Ensayo exploratorio de sensibilidad temporal. Solo perfiles, nunca modifica la decisión."""

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1] / "build/ciclos312"
DATA = ROOT / "Elasticidad317.csv"
AXIS = 0.5 + 0.25 * np.arange(38)
BANKS = ("examen", "confirmacion", "frontera")
DELAYS = (-0.5, 0.0, 0.5)


def resample(x, d):
    # Desplazar la ventana de 7 s manteniendo fijos los extremos y sin copiar una meseta ficticia.
    z = np.interp(AXIS, [0.5, 7 + d, 9.75], [0.5, 7, 9.75])
    lo = np.floor((z - 0.5) * 4).astype(int).clip(0, 36)
    a = ((z - AXIS[lo]) * 4).astype("f")
    return (1 - a[None, :, None]) * x[:, lo] + a[None, :, None] * x[:, lo + 1]


def target(t, d):
    return float(np.interp(t, [0.5, 7, 9.75], [0.5, 7 + d, 9.75]))


def trial(bank):
    from sello316 import verify
    from senal315 import predict

    verify()
    path = BASE / "lectura" / bank / "entradas/Aestres.npz"
    with np.load(path, allow_pickle=False) as f:
        profile = f["profile"]
        geom = f["geom"].astype(bool)
    x = profile[geom]
    assert np.array_equal(resample(x, 0), x)
    predictions = []
    for delay in DELAYS:
        z = predict(resample(x, delay))
        predictions.append((np.median(z[:, :, 1], axis=1), z[:, :, 0].mean(1)))
    rows = json.loads(path.with_suffix(".json").read_text())
    ids = {j: i for i, j in enumerate(np.flatnonzero(geom))}
    out = []
    for r in rows:
        if r["index"] not in ids:
            continue
        i = ids[r["index"]]
        item = {"bank": bank, "seed": r["seed"], "key": r["key"], "T": r["T"]}
        for name, (t, p) in zip(("early", "base", "late"), predictions, strict=True):
            item[name] = float(t[i])
            item[name + "P"] = float(p[i])
        out.append(item)
    assert len(out) == len(x)
    verify()
    (BASE / (bank + "-tiempo.json")).write_text(json.dumps(out, allow_nan=False))
    print(bank, len(out), flush=True)


def join():
    rows = [
        r for k in BANKS for r in json.loads((BASE / (k + "-tiempo.json")).read_text())
    ]
    with DATA.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def stats(rows):
    t = np.array([float(r["T"]) for r in rows])
    p = np.array([float(r["base"]) for r in rows])
    actual = np.array([target(u, 0.5) - target(u, -0.5) for u in t])
    inferred = np.array([float(r["late"]) - float(r["early"]) for r in rows])
    diff = p - t
    assert np.all(actual > 0)
    return {
        "n": len(t),
        "hands": len({r["seed"] for r in rows}),
        "bias": float(diff.mean()),
        "mae": float(abs(diff).mean()),
        "actual": float(np.median(actual)),
        "inferred": float(np.median(inferred)),
        "direction": int((inferred > 0).sum()),
        "ratio": float(np.median(inferred / actual)),
        "within": int((abs(diff) < 0.5).sum()),
        "reference": float(np.median(t)),
        "prediction": float(np.median(p)),
        "constant7": float(abs(t - 7).mean()),
    }


def audit():
    with DATA.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r["key"] for r in rows})
    valid = [r for r in rows if r["T"]]
    controls = [r for r in rows if not r["T"]]
    z = {
        "main": stats([r for r in valid if r["bank"] != "frontera"]),
        "boundary": stats([r for r in valid if r["bank"] == "frontera"]),
        "controls": len(controls),
        "high": {
            k: sum(float(r[k + "P"]) > 0.95 for r in controls)
            for k in ("early", "base", "late")
        },
    }
    for lo in [6.0, 6.5, 7.0, 7.5, 8.0]:
        use = [
            r
            for r in valid
            if lo <= float(r["T"]) < lo + 0.5 and (r["bank"] != "frontera" or lo >= 8)
        ]
        z[str(lo)] = stats(use)
    (ROOT / "Elasticidad317.json").write_text(
        json.dumps(z, indent=2, allow_nan=False) + "\n"
    )
    print(z["main"], z["boundary"])


if __name__ == "__main__":
    if "--serie" in sys.argv:
        k = sys.argv[-1]
        if k not in BANKS:
            raise ValueError(k)
        trial(k)
    else:
        if "--juntar" in sys.argv:
            join()
        audit()
