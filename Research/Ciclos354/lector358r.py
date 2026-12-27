"""Revisión de 358. Para elegir una lectura solo consume predicciones de una película."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from banco354 import HERE
from lector358 import show
from lector358 import verify as previous
from medir355 import measurements
from politica357 import config, decide
from preparar355 import combine, raw

SEAL = HERE / "Sello358R.json"


def revision(readings, m):
    base = readings["base"]
    if not m["valid"]:
        return base
    if base:
        return readings["selector"] if m["optical"] < -2 else base
    if abs(m["t"] - m["clock"]) >= 0.5 or max(m["t"], m["high"], m["clock"]) >= 7.5:
        return None
    add = readings["amplia"] if m["optical"] >= 2 else readings["principal"]
    if add is not None and not (add["side"] == -1 and add["t"] < 7.5):
        raise ValueError("Categoría no permitida")
    return add


def signature():
    names = [
        "Revision.md",
        "reserva358.py",
        "reserva358.sh",
        "lector358r.py",
        "Sello358.json",
        "Examen358.csv",
        "Replica358.csv",
        "Regresion358.csv",
        "Adicional358.csv",
        "Resultados358.json",
    ]
    return {k: sha256((HERE / k).read_bytes()).hexdigest() for k in names}


def verify():
    previous()
    if json.loads(SEAL.read_text()) != signature():
        raise ValueError("Cambió la revisión")


def analyze(path):
    from lector334r import analyze as baseline
    from optica342 import capture
    from tejido343 import observation

    r = baseline(path)
    p = r["334"]
    old = (
        {"t": float(p["t90"]), "side": int(r["side"]), "at": float(p["at"])}
        if p
        else None
    )
    a = capture(path)
    if "reject" in a:
        return old, old, old
    info, _ = measurements(combine([raw(observation(**a))]))
    decisions, _ = decide(old, info[0], config())
    return old, decisions["principal"], revision(decisions, info[0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sellar", action="store_true")
    group.add_argument("--video", type=Path)
    args = parser.parse_args()
    if args.sellar:
        previous()
        with SEAL.open("x") as f:
            f.write(json.dumps(signature(), indent=2) + "\n")
    verify()
    if args.video:
        if not args.video.is_file():
            parser.error("Falta el archivo")
        try:
            decisions = analyze(args.video)
        except ValueError as exc:
            parser.exit(2, f"Sin lectura · {exc}\n")
        print("Laboratorio retrospectivo · investigación")
        for k, y in zip(("334R", "358", "358R"), decisions, strict=True):
            print(k, "·", show(y))
