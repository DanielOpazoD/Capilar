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
    "directa570": {
        "modelo": "674",
        "lector": "Ciclos667/lector674.py",
        "entrada": "Exportación JSON de Directa 570 con --retirada-us",
        "comparacion": "../Ciclos667/Balance674.csv",
    },
}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "archivo",
        nargs="?",
        type=Path,
        help="Señal NPZ de dos luces o JSON de Directa 570",
    )
    cli.add_argument(
        "--retirada-us",
        type=int,
        help="Instante del primer movimiento de retirada en el reloj de la cámara",
    )
    cli.add_argument(
        "--guardar-color",
        type=Path,
        help="Archivo CSV nuevo para el color relativo bajo luz fija en Directa 570",
    )
    cli.add_argument(
        "--guardar-componentes",
        type=Path,
        help="CSV nuevo con el contraste estimado de tejido, entorno y procesado de cámara",
    )
    cli.add_argument(
        "--guardar-luz-constante",
        type=Path,
        help="CSV de cambios de color estimados por la red regional 654 con luz fija",
    )
    cli.add_argument(
        "--guardar-fusion",
        type=Path,
        help="CSV de las 13 zonas con la corrección adaptativa de luz de 660",
    )
    cli.add_argument(
        "--guardar-hipotesis",
        type=Path,
        help="CSV de trayectorias de recuperación continua y limitada de 661",
    )
    args = cli.parse_args()
    if any(
        (
            args.guardar_color,
            args.guardar_componentes,
            args.guardar_luz_constante,
            args.guardar_fusion,
            args.guardar_hipotesis,
        )
    ) and (args.archivo is None or args.archivo.suffix.lower() != ".json"):
        cli.error("La exportación de color requiere Directa 570")
    if args.archivo is None:
        if args.retirada_us is not None:
            cli.error("Falta el archivo de Directa 570")
        print(json.dumps(ACTUAL, ensure_ascii=False, indent=2))
        return
    if not args.archivo.is_file():
        cli.error("No se encontró el archivo")
    extension = args.archivo.suffix.lower()
    if extension == ".json":
        if args.retirada_us is None:
            cli.error("Directa 570 requiere --retirada-us")
        spec = ACTUAL["directa570"]
        deps = (
            667,
            660,
            653,
            644,
            637,
            630,
            623,
            614,
            608,
            602,
            601,
            596,
            590,
            584,
            576,
            570,
            564,
        )
        flags = ["--retirada-us", str(args.retirada_us), "--modo", spec["modelo"]]
        if args.guardar_color is not None:
            flags += ["--guardar-color", str(args.guardar_color.resolve())]
        if args.guardar_componentes is not None:
            flags += ["--guardar-componentes", str(args.guardar_componentes.resolve())]
        if args.guardar_luz_constante is not None:
            flags += [
                "--guardar-luz-constante",
                str(args.guardar_luz_constante.resolve()),
            ]
        if args.guardar_fusion is not None:
            flags += ["--guardar-fusion", str(args.guardar_fusion.resolve())]
        if args.guardar_hipotesis is not None:
            flags += ["--guardar-hipotesis", str(args.guardar_hipotesis.resolve())]
    elif extension == ".npz":
        if args.retirada_us is not None:
            cli.error("El formato NPZ ya comienza en la retirada")
        spec = ACTUAL
        deps = (584, 576, 570, 564)
        flags = ["--version", spec["modelo"]]
    else:
        cli.error("Se requiere un archivo NPZ de dos luces o JSON de Directa 570")
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(str(ROOT / f"Ciclos{i}") for i in deps)
    process = subprocess.run(
        [
            sys.executable,
            "-B",
            str(ROOT / spec["lector"]),
            str(args.archivo.resolve()),
            *flags,
        ],
        env=env,
        check=False,
    )
    if process.returncode:
        raise SystemExit(process.returncode)


if __name__ == "__main__":
    main()
