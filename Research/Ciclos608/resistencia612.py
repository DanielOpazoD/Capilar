"""Prueba adicional tras el examen, sin reajuste. No se añade a la estimación primaria."""

import json
import os

import numpy as np

from generar612 import WORK, preparar, simular

EXTRA = {
    "consistencia612": (6400000, 1024, "general"),
    "cambio612": (6402000, 1024, "otrasLuces"),
}


def run():
    import torch

    from decision611 import decide
    from evaluar612 import stats
    from reconstruir610 import restore

    results = {}
    for name, (start, count, kind) in EXTRA.items():
        if not (WORK / (name + "_607.npz")).exists():
            simular(name, start, count, kind)
            preparar(name)
        torch.set_num_threads(3)
        batches = []
        for path in sorted((WORK / name).glob("raw*.npz")):
            with np.load(path) as data:
                z, q, p = [data[k] for k in ("z", "q", "pos")]
            for i in range(0, len(z), 192):
                sel = slice(i, i + 192)
                f, _ = restore(
                    z[sel], q[sel], p[sel], device=os.environ.get("CAPILAR_610", "cpu")
                )
                batches.append(f)
        f = {k: np.concatenate([a[k] for a in batches]) for k in batches[0]}
        with np.load(WORK / f"{name}_607.npz") as a:
            d = decide(a["t"], a["score"], a["valid"], f)
            b = a["d"]
        rows = json.loads((WORK / f"{name}.json").read_text())
        assert len(rows) == len(d) == len(b) == 8 * count
        results[name] = {"607": stats(rows, b, b), "612": stats(rows, d, b)}
        for k, m in results[name].items():
            a = m["tramos"]["todas"]
            print(
                name,
                k,
                a["cifras"],
                a["estricto"],
                a["mae"],
                m["fp"],
                m["fpNuevo"],
                m["anticipa"],
                m["anticipaNueva"],
                flush=True,
            )
    (WORK / "Resistencia612.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
