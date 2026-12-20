"""Contraste pareado post hoc sobre los controles que detuvieron la promoción."""

from pathlib import Path
import numpy as np
from verificar import read, OUT, ROOT, score
import json

cache = ROOT.parents[1] / "build/ciclos114/119"


def raw(r):
    with np.load(cache / "raw" / (r["key"] + ".npz"), allow_pickle=False) as z:
        assert z["digest"].item() == r["sha"]
        return z["x"][1:, :127, :3].astype(float)


def analyze():
    rows = read("Lecturas.json")
    curves = read("Curvas.json")
    result = []
    for r in rows:
        if r["T"] is not None or not score(r, r["event"])["fp"]:
            continue
        assert r["slot"] == 1
        twin = next(t for t in rows if t["seed"] == r["seed"] and t["slot"] == 0)
        params = json.loads((cache / r["arm"] / f"{r['seed']}.json").read_text())
        assert params[1]["mode"] == "brusca" and params[1]["key"] == r["key"]
        assert r["onset"] == twin["onset"]
        err = np.abs(raw(params[0]) - raw(params[1]))
        variants = []
        for t in (twin, r):
            votes = {
                k: float(0.7 * v[-1] + 0.3 * np.mean(v[-3:]))
                for k, v in curves[t["key"]].items()
            }
            variants.append(
                dict(
                    slot=t["slot"],
                    truth=t["T"],
                    vote=votes,
                    diagnostic=t["diagnostic"],
                    dates={
                        k: t[k]["t90"] if t[k] else None
                        for k in ["origin", "base", "graph", "event"]
                    },
                )
            )
        result.append(
            dict(
                hand=r["seed"],
                limit=1 - params[1]["ceiling"],
                variants=variants,
                meanAbsRGB=err.mean((1, 2)).tolist(),
                tailMean=float(err[-4:].mean()),
                peakMean=float(err.mean((1, 2)).max()),
            )
        )
    print([(a["hand"], a["limit"], a["tailMean"], a["peakMean"]) for a in result])
    (OUT / "Detenciones.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    analyze()
