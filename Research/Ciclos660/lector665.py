"""Lectura y exportación de los cambios de color del pulpejo bajo luz fija."""

import argparse
import csv
import json
from pathlib import Path

import lector627
import lector659
import numpy as np

import decision663
from tomar663 import read

CURRENT = json.loads(Path(__file__).with_name("Adopcion665.json").read_bytes())[
    "actual"
]
MODES = tuple(dict.fromkeys((CURRENT, *lector659.MODES)))
if CURRENT not in decision663.MODES:
    raise ValueError("Lector de adopción desconocido")


def predict(z, q, pos, mode=CURRENT):
    if mode not in MODES:
        raise ValueError("Lector desconocido")
    if mode in lector659.MODES:
        return lector659.predict(z, q, pos, mode)
    return read(z, q, pos, mode)[0]


def write_hypotheses(path, curves):
    if curves.shape != (101, 3) or not np.isfinite(curves).all():
        raise ValueError("Trayectorias incompletas")
    with Path(path).open("x", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(
            (
                "tiempo_s",
                "hipotesis_continua",
                "hipotesis_parcial",
                "indice_divergencia",
            )
        )
        writer.writerows((i / 10, *v) for i, v in enumerate(curves))


def analyze(
    doc,
    release_us,
    mode=CURRENT,
    csv_file=None,
    components=None,
    fixed_file=None,
    hybrid_file=None,
    curves_file=None,
):
    if mode not in MODES:
        raise ValueError("Lector desconocido")
    paths = [
        Path(p).resolve()
        for p in (csv_file, components, fixed_file, hybrid_file, curves_file)
        if p is not None
    ]
    if len(set(paths)) != len(paths):
        raise ValueError("Cada exportación necesita un archivo nuevo diferente")
    if any(p.exists() or p.is_symlink() for p in paths):
        raise FileExistsError("Elige archivos nuevos para exportar")
    if any(not p.parent.is_dir() for p in paths):
        raise FileNotFoundError("Falta la carpeta de destino")
    if mode in lector659.MODES and not (hybrid_file or curves_file):
        return lector659.analyze(
            doc, release_us, mode, csv_file, components, fixed_file
        )
    fields = []

    def reader(z, q, pos, name):
        if name in lector659.MODES and name != "657P":
            raise ValueError(
                "Los mapas nuevos se exportan desde 657P o el lector actual"
            )
        result = read(z, q, pos, name, fields.append)[0]
        if name == "657P":
            # Una petición de mapas no debe cambiar ni la cifra histórica
            # ni su comparador, que era 648S en la versión original.
            return lector659.predict(z, q, pos, name)
        return result

    result = lector627.analyze_with(
        doc, release_us, mode, csv_file, components, reader, "Redes 654"
    )
    if fields:
        fixed, hybrid, curves = fields[0]
        if fixed_file:
            lector659.write_fixed(fixed_file, fixed)
            result["muestrasLuzConstante"] = len(fixed) * 13
            result["origenLuzConstante"] = (
                "Redes 654. Contrastes 22 × Δlog de R/G, B/G y G."
            )
        if hybrid_file:
            lector659.write_fixed(hybrid_file, hybrid)
            result["muestrasFusion"] = len(hybrid) * 13
            result["origenFusion"] = (
                "Detalle espacial de 609 y media de 609 y 654 según 660. Contrastes 22 × Δlog de R/G, B/G y G."
            )
        if curves_file:
            write_hypotheses(curves_file, curves)
            result["hipotesis"] = (
                "Escenarios de recuperación entre 0 y 1 condicionados a que exista señal tisular. La divergencia es un índice sin calibración. Estas curvas no confirman el cruce."
            )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument("--retirada-us", type=int, required=True)
    parser.add_argument("--modo", choices=MODES, default=CURRENT)
    parser.add_argument(
        "--guardar-color", type=Path, help="Reconstrucción histórica de 609"
    )
    parser.add_argument("--guardar-componentes", type=Path)
    parser.add_argument(
        "--guardar-luz-constante", type=Path, help="Estimación regional de 654"
    )
    parser.add_argument(
        "--guardar-fusion", type=Path, help="Estimación combinada de 660"
    )
    parser.add_argument(
        "--guardar-hipotesis", type=Path, help="Curvas alternativas estimadas por 661"
    )
    parser.add_argument(
        "--referencia-s", type=float, help="Solo para auditar el resultado"
    )
    args = parser.parse_args()
    try:
        if args.referencia_s is not None and not 0 < args.referencia_s <= 8:
            raise ValueError("El cruce de referencia debe estar en (0,8] s")
        result = analyze(
            json.loads(args.archivo.read_bytes()),
            args.retirada_us,
            args.modo,
            args.guardar_color,
            args.guardar_componentes,
            args.guardar_luz_constante,
            args.guardar_fusion,
            args.guardar_hipotesis,
        )
        print(
            json.dumps(
                lector627.audit(result, args.referencia_s),
                ensure_ascii=False,
                allow_nan=False,
                indent=2,
            )
        )
    except (OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
