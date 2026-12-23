"""Comparación de la ruta individual con el lote, sin acceso a las etiquetas al inferir."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from serie342 import init

from banco348 import HERE, B, records
from lector352 import analyze, verify


def single(job):
    k, digest = job
    path = B / f"clips/{k}.mp4"
    assert sha256(path.read_bytes()).hexdigest() == digest
    d, w, _ = analyze(path)
    return k, d, w


def main():
    verify()
    samples = []
    old = {}
    for tag in ("examen", "replica"):
        group = records(tag)
        with (HERE / (tag.capitalize() + "352.csv")).open() as f:
            old.update({r["key"]: r for r in csv.DictReader(f)})
        # Una variante de cada tipo, repartidas sobre los cinco tramos y ambas familias.
        samples.extend((r["key"], r["sha"]) for r in group[:49:8])
        # Añadir una lectura corregida cuando haya alguna.
        options = [
            r
            for r in group
            if float(old[r["key"]]["weight"]) > 0
            and (r["key"], r["sha"]) not in samples
        ]
        if options:
            samples.append((options[0]["key"], options[0]["sha"]))
    result = []
    with ProcessPoolExecutor(4, initializer=init) as pool:
        for k, readings, weight in pool.map(single, samples):
            r = old[k]
            delta = 0.0
            for name, v in readings.items():
                assert bool(v) == bool(r[name + "_t"])
                if v:
                    assert int(r[name + "_side"]) == v["side"]
                    delta = max(
                        delta,
                        *(abs(v[u] - float(r[name + "_" + u])) for u in ("t", "at")),
                    )
            assert delta < 0.0001
            result.append(
                {
                    "key": k,
                    "maxError": delta,
                    "weightDiff": abs(weight - float(r["weight"])),
                    "emitted": bool(readings["mezcla"]),
                }
            )
    verify()
    (HERE / "Paridad352.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
