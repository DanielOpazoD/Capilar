"""Revisión secundaria. Usa solo las salidas de 370 calculadas en un archivo."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

from banco366 import HERE
from lector370 import analyze, display
from lector370 import verify as original


def refine(readings, evidence):
    e = evidence
    value = readings["candidato"]
    if not e:
        return value, "sin seguimiento"
    if value and value["side"] == 1 and value != readings["cifras"]:
        if e["pmin"] >= 0.70:
            return value, "prolongado"
        value = readings["cifras"]
    prev = readings["principal"]
    if (
        prev
        and prev["side"] == -1
        and not readings["estricta"]
        and e["pmax"] < 0.5
        and e["clock"] < 7.5
        and e["strong"] >= 2
        and e["upper"] <= 0.1
    ):
        return prev, "acuerdo con 364"
    if not value or value["side"] != -1 or not prev or prev["side"] != -1:
        return value, "sin cambio"
    if value["t"] > prev["t"] and prev["t"] >= 5.5:
        # Reducir la corrección al alza cuando la red se acerca a la frontera.
        return dict(value, t=0.75 * prev["t"] + 0.25 * value["t"]), "ajuste acotado"
    return value, "sin cambio"


def signature():
    return {
        f: sha256((HERE / f).read_bytes()).hexdigest()
        for f in (
            "Sello370.json",
            "revision370.py",
            "replicar370.py",
            "replicar370.sh",
            "Revision370.md",
        )
    }


SEAL = HERE / "Sello370R.json"


def verify():
    original()
    if not __debug__ or signature() != json.loads(SEAL.read_text()):
        raise ValueError("Sello 370R")


def run(path):
    verify()
    readings, e, why = analyze(path)
    value, how = refine(readings, e)
    return dict(readings, revisada=value), why, how


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sellar", action="store_true")
    group.add_argument("--video", type=Path)
    args = parser.parse_args()
    if args.sellar:
        original()
        with SEAL.open("x") as f:
            f.write(json.dumps(signature(), indent=2) + "\n")
    verify()
    if args.video:
        if not args.video.is_file():
            parser.error("Video ausente")
        try:
            readings, why, how = run(args.video)
        except ValueError as e:
            parser.exit(2, f"Sin lectura · {e}\n")
        print("Investigación · 370", display(readings["candidato"]), why)
        print("Investigación · 370R", display(readings["revisada"]), how)
