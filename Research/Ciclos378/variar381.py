"""Sensibilidad a la posición de la retirada en la película y a la cadencia de cámara."""

import json

import numpy as np

from cortos381 import inspect
from evaluar381 import HERE, fetch, selected, signature, summary


def main():
    rng = np.random.default_rng(381)
    rows = []
    for i, r in enumerate(selected("comparacion")):
        t, x = fetch(r)
        offset = float(rng.uniform(0.50, 2.50))
        index = int(np.searchsorted(t, r["start"] - offset))
        k = np.flatnonzero((t >= t[index]) & (t <= t[index] + 3.60 + 1e-6))
        outcomes = {}
        for name, stride in [("nativa", 1), ("mitad", 2)]:
            subset = k[::stride]
            u = t[subset]
            d = inspect(u, x[subset])
            assert u[0] <= r["start"] <= u[-1]
            found = d["retirada_s"]
            elapsed = r["start"] - u[0]
            d.update(
                presente=True,
                alcanzado=bool(r["T"] and u[-1] + 1e-6 >= r["start"] + r["T"]),
                error_s=float(found - elapsed) if found is not None else None,
            )
            outcomes[name] = d
        rows.append({"ventanas": outcomes, "posicion": elapsed})
        if i % 40 == 39:
            print("posicion", i + 1, flush=True)
    result = {
        "huella": signature(),
        "videos": len(rows),
        "semilla": 381,
        "rango_s": [
            float(min(r["posicion"] for r in rows)),
            float(max(r["posicion"] for r in rows)),
        ],
    }
    for name in ("nativa", "mitad"):
        result[name] = summary(rows, name)
    diffs = [
        abs(a["retirada_s"] - b["retirada_s"])
        for r in rows
        if (a := r["ventanas"]["nativa"])["retirada_s"] is not None
        and (b := r["ventanas"]["mitad"])["retirada_s"] is not None
    ]
    result["comunes"] = len(diffs)
    result["cambios_mayores_100ms"] = sum(d > 0.10 for d in diffs)
    (HERE / "Variacion381.json").write_text(
        json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
