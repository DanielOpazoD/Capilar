"""Lector en evaluación. No modifica el T90 de la aplicación."""

import json
from pathlib import Path

from confirmar334 import SEAL, seal
from lector334 import analyze as original
from lector334 import display
from respaldo334 import PARAM, apply
from sello334 import verify


def check():
    verify()
    if json.loads(SEAL.read_text()) != seal():
        raise ValueError("Cambios posteriores a la réplica de 334R")


def analyze(path):
    return apply(original(path), json.loads(PARAM.read_text()))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Capilar 334R · experimental")
    parser.add_argument("video", type=Path)
    args = parser.parse_args()
    check()
    if not args.video.is_file():
        parser.error("Video ausente")
    try:
        print(display(analyze(args.video)))
    except ValueError as error:
        parser.exit(2, f"Sin lectura · {error}\n")
