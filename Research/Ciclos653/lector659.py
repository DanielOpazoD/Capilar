"""Lectura experimental de una exportación Directa 570 con retirada identificada."""

import argparse
import csv
import json
from pathlib import Path

import inferir631
import inferir638
import inferir645
import lector627
import lector652
import numpy as np
from huella647 import spatial
from observacion576 import C

import inferir654

ADOPTION = Path(__file__).with_name("Adopcion659.json")
CURRENT = json.loads(ADOPTION.read_bytes())["actual"] if ADOPTION.exists() else None
MODES = tuple(dict.fromkeys(k for k in (CURRENT, *lector652.MODES) if k))
HEADER = (
    "tiempo_s",
    "zona",
    "x",
    "y",
    "luz_constante_RG",
    "luz_constante_BG",
    "luz_constante_G",
)


def _check(mode):
    if mode is None:
        raise ValueError("Falta la decisión de adopción del lector 659")
    if mode not in MODES:
        raise ValueError("Modo desconocido")


def _regional(args):
    if len(args[0]) != 1:
        raise ValueError("Se necesita una sola exposición")
    u, parts, fixed = inferir654.predict(*args)
    if (
        not u["ok"][0]
        or parts.shape != (1, 101, 3)
        or fixed.shape != (1, 101, 13, 3)
        or not np.isfinite(parts).all()
        or not np.isfinite(fixed).all()
    ):
        raise ValueError("Reconstrucción regional incompleta")
    return u, parts, fixed[0]


def _predict(z, q, pos, mode, capture):
    _check(mode)
    if mode in lector652.MODES:
        # Las ramas archivadas no usan 654 para decidir la fecha.
        result = lector652.predict(z, q, pos, mode)
        if capture is not None and result[2] is not None:
            capture(_regional((z[None], q[None], pos[None]))[2])
        return result

    import decision657
    import perfil656

    def measure(a, f, args, _parts, name):
        g, _ = inferir631.predict(*args)
        h, _ = inferir638.predict(*args)
        k, _ = inferir645.predict(*args)
        u, parts, fixed = _regional(args)
        s = spatial(args[0])
        r = perfil656.extract(*args)
        answers = decision657.candidates(a, f, g, h, k, s, u, r)
        if name not in answers:
            raise ValueError("La decisión de adopción no corresponde a esta versión")
        before, after = answers["648S"][0], answers[name][0]
        if not np.isnan(after) and not (0 < after <= 8):
            raise ValueError("Tiempo fuera de la ventana de observación")
        detail = {
            "decision648S": "con cifra" if np.isfinite(before) else "sin cifra",
            "nuevaMedicion": bool(np.isnan(before) and np.isfinite(after)),
            "medicionRetirada": bool(np.isfinite(before) and np.isnan(after)),
            "dispersionEspectral_s": float(g["dt"][0]),
            "dispersionExtendida_s": float(h["dt"][0]),
            "dispersionRedes645_s": float(k["dt"][0]),
            "dispersionRedes654_s": float(u["dt"][0]),
            "diferenciaEntreRelojes_s": float(abs(h["t"][0] - k["t"][0])),
            "diferencia645y654_s": float(abs(k["t"][0] - u["t"][0])),
            "errorDeCierre": float(
                abs(parts[0].sum(1) - args[0][0, 20:, :13, 0].mean(1)).mean()
            ),
        }
        if capture is not None:
            capture(fixed)
        return after, parts, detail

    return lector627.process(z, q, pos, mode, measure)


def predict(z, q, pos, mode=CURRENT):
    """Mismo contrato de cinco salidas que lector652.predict."""
    return _predict(z, q, pos, mode, None)


def write_fixed(path, fixed):
    """Cambios estimados respecto del reposo bajo luz constante, sin RGB absoluto."""
    if fixed.shape != (101, 13, 3) or not np.isfinite(fixed).all():
        raise ValueError("Se requieren 101 instantes, 13 zonas y tres canales finitos")
    with Path(path).open("x", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(HEADER)
        for i, frame in enumerate(fixed):
            for j, (x, y) in enumerate(C):
                writer.writerow([i / 10, j, x, y, *frame[j]])


def analyze(
    doc, release_us, mode=CURRENT, csv_file=None, components=None, fixed_file=None
):
    _check(mode)
    csv_file, components, fixed_file = (
        Path(p) if p is not None else None for p in (csv_file, components, fixed_file)
    )
    paths = [p for p in (csv_file, components, fixed_file) if p is not None]
    if len({p.resolve() for p in paths}) != len(paths):
        raise ValueError(
            "Usa archivos diferentes para zonas, componentes y luz constante"
        )
    if any(p.exists() or p.is_symlink() for p in paths):
        raise FileExistsError("Elige archivos nuevos para exportar")
    if any(not p.parent.is_dir() for p in paths):
        raise FileNotFoundError("Falta la carpeta de destino")
    if mode in lector652.MODES and fixed_file is None:
        return lector652.analyze(doc, release_us, mode, csv_file, components)

    maps = []

    def reader(z, q, pos, name):
        return _predict(
            z, q, pos, name, maps.append if fixed_file is not None else None
        )

    source = {"641S": "Redes 638", "648S": "Redes 645"}.get(mode, "Redes 654")
    result = lector627.analyze_with(
        doc, release_us, mode, csv_file, components, reader, source
    )
    if fixed_file is not None and maps:
        write_fixed(fixed_file, maps[0])
        result["muestrasLuzConstante"] = 101 * 13
        result["origenLuzConstante"] = (
            "Redes 654. Cambio estimado por zona desde el reposo con luz fija. "
            "Canales 22·Δlog(R/G), 22·Δlog(B/G) y 22·Δlog(G)."
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument("--retirada-us", type=int, required=True)
    parser.add_argument("--modo", choices=MODES, default=CURRENT)
    parser.add_argument(
        "--guardar-color", type=Path, help="Reconstrucción histórica por zona de 609"
    )
    parser.add_argument("--guardar-componentes", type=Path)
    parser.add_argument(
        "--guardar-luz-constante",
        type=Path,
        help="CSV nuevo con los cambios estimados por 654 en 13 zonas y 101 instantes",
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
