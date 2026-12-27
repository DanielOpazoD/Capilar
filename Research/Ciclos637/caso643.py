"""Explica una falsa alarma de 642 después de la selección, sin cambiar el modelo."""

import csv
import json

import numpy as np
from transferencia602 import family

from banco637 import EXAM, WORK
from inferir638 import predict


def paired(seed):
    tissue = []
    raw = family(seed, on_tissue=tissue.append)
    truth = tissue[0]
    results = {}
    for key, index in zip(("llega", "mixta"), (0, 6), strict=True):
        label, time, phase, z, q, pos = raw[index]
        if label != key:
            raise ValueError("Par incorrecto")
        s = truth[index]
        fixed = 22 * (s[:, :, 0] - s[:, :, 1]).mean(1)
        observed = z[20:, :13, 0].mean(1)
        args = [np.array(v[None], dtype="f") for v in (z, q, pos)]
        _, parts = predict(*args)
        signals = {
            "fase": phase,
            "fijo": fixed,
            "camara": observed,
            "red": parts[0, :, 0],
        }
        results[key] = {
            "id": f"{seed}.{index}",
            "T90": time if time else None,
            **{k: v.astype(float).round(6).tolist() for k, v in signals.items()},
        }
    return results


def run():
    seed = 10002011
    first, n = EXAM["e642"]
    if not first <= seed < first + n:
        raise ValueError("Caso fuera del ensayo")
    data = paired(seed)
    with (WORK / "Predicciones642.csv").open() as stream:
        cases = {
            d["id"]: d
            for d in csv.DictReader(stream)
            if d["grupo"] == str(seed) and d["condicion"] == "base"
        }
    for item in data.values():
        d = cases[item["id"]]
        if item["T90"] != (float(d["T90"]) if d["T90"] else None):
            raise ValueError("La simulación no reproduce la etiqueta original")
        item["lecturas"] = {
            k: float(d[k]) if d[k] else None
            for k in ("636", "641S", "641M", "641A", "641G")
        }
    for k in ["fijo", "camara", "red"]:
        diff = np.abs(np.subtract(data["llega"][k], data["mixta"][k]))
        print(k, float(diff.max()), float(diff[80:].mean()))
    (WORK / "Caso643.json").write_text(
        json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    run()
