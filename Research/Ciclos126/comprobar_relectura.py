"""Contrastar la ejecución uno a uno con los lotes sin volver a abrir los videos."""

import math
from verificar131 import read


def main():
    rows = read("Lecturas.json")
    control = [
        r
        for r in rows
        if bool(r["event"]) != bool(r["base"])
        or (r["event"] and r["T"] is None)
        or r["slot"] == r["seed"] % 10
    ]
    for source, expected in [
        ("Relectura.json", control),
        ("RelecturaTotal.json", rows),
    ]:
        logs = read(source)
        if [z["key"] for z in logs] != [z["key"] for z in expected]:
            raise ValueError(f"Falta una toma o cambió el orden en {source}")
        errors = [
            z
            for z in logs
            if z["different"]
            or not math.isfinite(z["maxAbs"])
            or not 0 <= z["maxAbs"] < 1e-4
        ]
        print(
            source,
            len(logs),
            "MP4",
            len(errors),
            "discrepancias",
            max(z["maxAbs"] for z in logs),
            "s de diferencia máxima",
        )
        if errors:
            raise ValueError(errors[:2])


if __name__ == "__main__":
    main()
