"""Comprobar qué aporta la extensión espacial frente a las demás señales combinadas."""

import json

import numpy as np

from entrenar433 import assess, fit, prepare
from espacio433 import score
from etiquetas434 import BANKS, HERE


def no_extent(x):
    # Por señal se conservan validez, pico y 36 estadísticas de textura. En cada
    # corte quedan los diez descriptores continuos, sin los doce de cobertura.
    a = x.reshape(len(x), 3, 105)
    tail = a[:, :, 39:].reshape(len(a), 3, 3, 22)
    out = np.concatenate(
        [a[:, :, :1], a[:, :, 2:39], tail[:, :, :, :10].reshape(len(a), 3, -1)], axis=2
    )
    return out.reshape(len(x), -1)


def main():
    a, _, y, lost, bank, good, mates = prepare()
    q = no_extent(a)
    report = {}
    for tag, label, ridge in [("cross", y, 95), ("lost", lost, 55)]:
        old = np.empty(len(a))
        full = np.empty(len(a))
        mask = good & (label >= 0)
        for n in BANKS:
            train = mask & (bank != n)
            test = bank == n
            pairs = None
            if tag == "cross":
                local = mates[train[mates].all(axis=1)]
                pairs = (np.cumsum(train) - 1)[local]
            # Comparar puntuaciones brutas antes de abstenerse por falta de zonas.
            full[test] = score(a[test], fit(a[train], label[train], ridge, pairs))
            old[test] = score(q[test], fit(q[train], label[train], ridge, pairs))
        delta = (full - label) ** 2 - (old - label) ** 2
        report[tag] = {}
        for n in (*BANKS, "all"):
            sel = mask if n == "all" else mask & (bank == n)
            report[tag][str(n)] = {
                "minusExtent": assess(label[sel], old[sel]),
                "full": assess(label[sel], full[sel]),
                "changeBrier": float(delta[sel].mean()),
            }
        print(tag, report[tag]["all"])
    (HERE / "Contrastes433.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
