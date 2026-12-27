"""Predicciones antes de consultar la respuesta. Sin datos de metadatos, nombre ni etiqueta."""

import os
import sys
import time

import torch
from capas66 import save, sha

from bancos76 import HERE, HOME  # isort: skip
from base74 import read

from archivo76 import DEV, GROUPS, read_group, redirect, sensors
from inferir76 import load
from perfiles76 import signatures

DEST = HOME / "salidas"


def fingerprint(g):
    with redirect(g) as p:
        return dict(
            reference=sha(p),
            code=[
                sha(HERE / name)
                for name in (
                    "Entrenamiento.json",
                    "Mapa.json",
                    "mapa76.py",
                    "perfiles76.py",
                    "inferir76.py",
                    "red76.py",
                )
            ],
        )


def rows(g):
    a = read(DEST / (g + ".json"))
    assert a["digest"] == fingerprint(g)
    records = read_group(g)
    outputs = a["outputs"]
    assert sum("index" in r for r in records) == len(outputs)
    for r in records:
        r["z"] = outputs[r["index"]] if "index" in r else None
    return records


def main(groups):
    torch.set_num_threads(2)
    DEST.mkdir(exist_ok=True)
    if set(groups) - set(DEV):
        from politica76 import verify

        verify()
    dev = os.getenv("DEVICE76", "mps" if torch.backends.mps.is_available() else "cpu")
    networks = [m.to(dev) for m in load()]
    for g in groups:
        assert g in GROUPS
        p = DEST / (g + ".json")
        if p.exists():
            rows(g)
            continue
        t = time.monotonic()
        x = sensors(g)
        results = signatures(networks, x)
        save(p, dict(digest=fingerprint(g), outputs=results))
        print(
            g,
            len(results),
            sum(bool(r["tests"]) for r in results),
            round(time.monotonic() - t, 1),
            flush=True,
        )


if __name__ == "__main__":
    main(sys.argv[1:] or DEV)
