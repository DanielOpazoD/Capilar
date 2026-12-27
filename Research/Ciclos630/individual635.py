"""Comparar lecturas individuales en CPU con el examen por lotes.

Incluye todos los cambios de admisión respecto de 629, incluso en controles,
y un caso estable de cada clase de decisión por exposición.
"""

import csv
import json

import numpy as np
import torch

import confirmar635
from banco630 import CAMERAS, WORK, blocks
from lector635 import CURRENT, predict


def check(b, rows, model=CURRENT, reader=predict):
    ref = np.array([float(r[model] or "nan") for r in rows])
    old = np.array([float(r["629"] or "nan") for r in rows])
    change = np.isfinite(ref) != np.isfinite(old)
    select = change.copy()
    for valid in (False, True):
        ix = np.flatnonzero((~change) & (np.isfinite(ref) == valid))
        if len(ix):
            select[ix[0]] = True
    start = 0
    delta = 0.0
    for arrays in blocks(b):
        n = len(arrays[0])
        for i in np.flatnonzero(select[start : start + n]):
            t = reader(*(x[i] for x in arrays), mode=model)[0]
            target = ref[start + i]
            if (t is None) != np.isnan(target):
                raise ValueError(f"Decisión distinta en {b} {start + i}")
            if t is not None:
                delta = max(abs(target - t), delta)
        start += n
    if start != len(rows) or delta > 0.0002:
        raise ValueError(f"Diferencia de reloj en {b} {start} {len(rows)} {delta}")
    return {
        "total": int(select.sum()),
        "cambios": int(change.sum()),
        "diferenciaMax_s": delta,
    }


def run():
    torch.set_num_threads(1)
    confirmar635.register()
    results = {}
    for key in ("", "Confirmacion"):
        with (WORK / f"Predicciones{key}635.csv").open() as file:
            rows = list(csv.DictReader(file))
        for split in sorted({r["replica"] for r in rows}):
            for light in CAMERAS:
                bank = split + light
                result = check(
                    bank,
                    [
                        r
                        for r in rows
                        if r["replica"] == split and r["condicion"] == light
                    ],
                )
                results[bank] = result
                print(bank, result, flush=True)
    (WORK / "Individual635.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    run()
