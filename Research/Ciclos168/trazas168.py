"""Comparación de las curvas contra la referencia temporal. Solo tras abrir el examen."""

import json
import numpy as np
from verificar173 import ROOT, read
from pares168 import load, TARGET

BASE = ROOT.parents[1] / "build/ciclos168"


def contrast():
    truth = np.load(BASE / "luz/estres.npz")
    index = {k: j for j, k in enumerate(truth["keys"])}
    cases = load("Codec.json")
    keys = {k for case in cases for k in case["keys"]}
    assert len(keys) == 192

    def outputs(rows, source, offset):
        f = np.load(BASE / source / "170.npz")
        assert len(f["level"]) == sum(r["idx"] is not None for r in rows)
        result = {}
        for r in rows:
            j = r["idx"]
            if j is None:
                continue
            v = {
                k: np.mean(f[k][j, offset::2], axis=0)
                for k in ("now", "level", "sd", "tail")
            }
            result[r["key"]] = dict(
                delta=float(r["onset"] - r["start"]),
                **{k: np.round(z.astype(float), 6).tolist() for k, z in v.items()},
            )
        return result

    mov = outputs(read("LecturasEstres.json"), "cache/estres173", 1)
    rgb = outputs(load("Lecturasrgb0.json"), "codec/cache/rgb0", 0)
    curves = {
        k: dict(
            reference=truth["canonical"][j].astype(float).tolist(),
            mov=mov.get(k),
            rgb=rgb.get(k),
        )
        for k, j in index.items()
    }
    metrics = {}
    for group in ("all", "positive", "negative"):
        rr = [
            r
            for r in read("LecturasEstres.json")
            if r["idx"] is not None
            and (group == "all" or bool(r["T"]) == (group == "positive"))
        ]
        jj = [index[r["key"]] for r in rr]
        assert truth["valid"][jj].all()
        target = truth["d"][jj]
        w = np.abs(target - 0.1) <= 0.03
        values = dict(n=len(rr), samples=int(w.sum()))
        for k in ("now", "level", "tail"):
            estimates = np.array([mov[r["key"]][k] for r in rr])
            y = target if k != "tail" else target - target[:, -1:]
            error = abs(estimates - y)
            values[k] = dict(
                mae=float(error.mean()),
                boundary=float(error[w].mean()),
                terminal=float(error[:, -3:].mean()),
            )
        metrics[group] = values
    (TARGET / "Trazas.json").write_text(
        json.dumps(curves, allow_nan=False, separators=(",", ":"))
    )
    (TARGET / "Trayectoria.json").write_text(
        json.dumps(metrics, indent=1, allow_nan=False) + "\n"
    )
    print(metrics["all"])


if __name__ == "__main__":
    contrast()
