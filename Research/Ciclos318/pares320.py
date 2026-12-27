"""Comparar los relojes internos con la misma mano y dos velocidades, antes de la decisión."""

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
TABLE = ROOT / "Pares320.csv"


def export():
    from senal315 import predict as legacy

    from senal321 import BUILD, predict

    with np.load(BUILD / "nube/banco318.npz", allow_pickle=False) as f:
        x = f["verifica_twin"]
        t = f["verifica_dates"]
    assert x.shape == (24, 4, 38, 184)
    rows = []
    for kind, view in [
        ("original", x[:, :, :, :92]),
        ("recomprimido", x[:, :, :, 92:]),
    ]:
        flat = view.reshape(-1, 38, 92)
        old = legacy(flat)
        current = predict(flat)
        for name, values in [
            ("316", old),
            *[(str(j), current[:, 2 * j : 2 * j + 2]) for j in range(4)],
            ("322", current[:, 2:]),
        ]:
            # Los dos primeros perfiles son eventos. El control gemelo de j está en 3-j.
            times = np.median(values[:, :, 1], axis=1).reshape(-1, 4)
            probabilities = values[:, :, 0].mean(1).reshape(-1, 4)
            for i, (a, b) in enumerate(t):
                for j, true in enumerate([a, b]):
                    same = np.array_equal(view[i, j], view[i, 3 - j])
                    if same:
                        assert (
                            abs(times[i, j] - times[i, 3 - j]) < 1e-5
                            and abs(probabilities[i, j] - probabilities[i, 3 - j])
                            < 1e-5
                        )
                    rows.append(
                        {
                            "mode": kind,
                            "model": name,
                            "seed": 27000073 + i,
                            "long": j,
                            "T": float(true),
                            "pred": float(times[i, j]),
                            "p": float(probabilities[i, j]),
                            "control": float(probabilities[i, 3 - j]),
                            "identical": int(same),
                        }
                    )
    with TABLE.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def stats(rows):
    assert len(rows) == 48 and all(
        a["seed"] == b["seed"] and (a["long"], b["long"]) == ("0", "1")
        for a, b in zip(rows[::2], rows[1::2], strict=True)
    )
    t, u, p, c = (
        np.asarray([float(r[k]) for r in rows]) for k in ["T", "pred", "p", "control"]
    )
    ratio = (u[1::2] - u[::2]) / (t[1::2] - t[::2])
    limit = (t >= 7.5) & (t < 8)
    return {
        "response": float(np.median(ratio)),
        "order": int((ratio > 0).sum()),
        "mae": float(abs(t - u).mean()),
        "bias": float((u - t).mean()),
        "hits": int((abs(u - t) < 0.5).sum()),
        "lateN": int(limit.sum()),
        "lateBias": float((u - t)[limit].mean()),
        "rank": int((p > c + 1e-5).sum()),
        "highNeg": int((c > 0.95).sum()),
        "identical": sum(int(r["identical"]) for r in rows),
    }


def audit():
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 576
    out = {}
    for kind in ["original", "recomprimido"]:
        out[kind] = {
            model: stats([r for r in rows if r["mode"] == kind and r["model"] == model])
            for model in ("316", "0", "1", "2", "3", "322")
        }
        print(kind, out[kind]["316"], out[kind]["322"])
    (ROOT / "Pares320.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if "--exportar" in sys.argv:
        export()
    audit()
