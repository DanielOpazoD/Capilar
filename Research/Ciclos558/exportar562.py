"""Una fila por video a los ocho segundos, indicando qué modelos se evaluaron."""

import csv
import math

import numpy as np

from paneles558 import HERE


def value(x):
    return round(float(x), 6) if math.isfinite(x) else ""


def classify(d, i, p):
    if not math.isfinite(p):
        return "abstención"
    if d["control"][i]:
        return "falso positivo"
    if not d["visible"][i]:
        return "anticipación"
    if not d["anatomy"][i]:
        return "tejido incorrecto"
    if abs(d["y"][i] - p) >= 0.5:
        return "error temporal"
    return "acierto"


def export():
    seen = set()
    with (HERE / "Comparacion562.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "serie",
                "mano",
                "caso",
                "crf",
                "archivo",
                "estado_a_8s",
                "referencia_T90_s",
                "geometria_compatible",
                *[
                    f"{k}_{col}"
                    for k in ("556", "562", "562R")
                    for col in ("interno_s", "emitido_s", "resultado")
                ],
            ]
        )
        for filename in ("Examen562.npz", "ExamenR562.npz"):
            with np.load(HERE / filename, allow_pickle=False) as data:
                d = dict(data)
            for i in np.flatnonzero(d["cut"] == 8):
                assert d["id"][i] not in seen
                seen.add(d["id"][i])
                state = (
                    "control"
                    if d["control"][i]
                    else "cruce"
                    if d["visible"][i]
                    else "pendiente"
                )
                row = [d[k][i] for k in ("group", "seed", "case", "crf", "id")]
                row += [
                    state,
                    value(d["y"][i]) if state != "control" else "",
                    int(d["anatomy"][i]),
                ]
                for est, pred in (
                    ("raw556", "original"),
                    ("estimate", "pred"),
                    ("memory", "predR"),
                ):
                    if pred not in d:
                        row += ["", "", "sin evaluar"]
                    else:
                        p = d[pred][i]
                        row += [value(d[est][i]), value(p), classify(d, i, p)]
                w.writerow(row)
    assert len(seen) == 1800


if __name__ == "__main__":
    export()
