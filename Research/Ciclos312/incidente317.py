"""Diagnóstico exploratorio de errores grandes y de frontera. Sin cambios del lector."""

import json

import numpy as np

from diagnostico317 import BASE, ROOT, measure
from extraer314 import init
from sello316 import verify
from senal315 import predict


def inspect(group, seed, result):
    init()
    verify()
    base = BASE / "ciclos312" / group
    rows = json.loads((base / f"reto/{seed}.json").read_text())
    done = []
    for r in rows:
        p = base / "reto/clips" / (r["key"] + ".mp4")
        stats, views = measure(("incidente", p, r))
        for k, z in views.items():
            out = predict(z[None])[0]
            stats[k + "P"] = float(out[:, 0].mean())
            stats[k + "T"] = float(np.median(out[:, 1]))
            stats[k + "D"] = float(np.median(out[:, 2]))
        print(stats["arm"], stats["T"], stats["knownT"], flush=True)
        done.append(stats)
    verify()
    (ROOT / result).write_text(json.dumps(done, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    inspect("examen", 26400073, "Incidente317.json")
    inspect("frontera", 26606060, "Alarma317.json")
    inspect("frontera", 26606077, "Anticipo317.json")
