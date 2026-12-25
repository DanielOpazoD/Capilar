"""Punto de entrada al modelo global de investigación de Capilar."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTUAL = {
    "modelo": "588B",
    "lector": "Ciclos584/lector588.py",
    "entrada": "NPZ con tiempo, luz y brillo de dos iluminadores modulados",
    "compatibleConDirecta570": False,
    "uso": "Investigación en simulación, sin validación clínica",
    "comparacion": "Comparacion588B.csv",
}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archivo", nargs="?", type=Path, help=ACTUAL["entrada"])
    args = cli.parse_args()
    if args.archivo is None:
        print(json.dumps(ACTUAL, ensure_ascii=False, indent=2))
        return
    if not args.archivo.is_file() or args.archivo.suffix.lower() != ".npz":
        cli.error("Se requiere un " + ACTUAL["entrada"])
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        str(ROOT / f"Ciclos{i}") for i in (584, 576, 570, 564)
    )
    subprocess.run(
        [
            sys.executable,
            "-B",
            str(ROOT / ACTUAL["lector"]),
            str(args.archivo.resolve()),
            "--version",
            ACTUAL["modelo"],
        ],
        env=env,
        check=True,
    )


if __name__ == "__main__":
    main()
