"""Una exportación de Directa 570 con tiempos de cámara, sin otros vídeos ni etiquetas."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from inferir616 import predict as spatial
from lector601 import audit
from lector607 import evidence607
from lector612 import NOTICE, export
from medicion601 import NEAR
from nativo594 import read as signals
from reconstruir610 import restore

import decision626
import decision628
from inferir625 import predict as network
from referencia625 import reference

MODES = tuple(dict.fromkeys(decision628.MODES + decision626.MODES))
CURRENT = "629"


def predict(z, q, pos, mode=CURRENT):
    if mode not in MODES:
        raise ValueError("Lector desconocido")
    return process(z, q, pos, mode, choose)


def choose(a, f, args, parts, mode):
    rule = decision628 if mode in decision628.MODES else decision626
    return rule.read(a, f, mode)[0], parts, {}


def process(z, q, pos, mode, decide, *, include_color=False):
    """Controles y evidencia compartidos por los lectores de una sola toma."""
    if not (np.isfinite(z).all() and np.isfinite(q).all()):
        return None, None, None, "Color o textura incompletos", None
    evidence = evidence607(z, q, pos)
    if evidence is None:
        return None, None, None, "La señal no supera los controles de entrada", None
    t, s, v, _, _ = evidence
    args = z[None], q[None], pos[None]
    old, curves = restore(*args)
    color = curves["red"][0]
    if not v[0]:
        return None, color, None, "Calidad, duración o concordancia insuficientes", None
    previous = spatial(*args, camera=True)
    a = reference(t, s, v, old, previous)
    f, parts = network(*args, ablation=True) if include_color else network(*args)
    # Los nuevos lectores pueden consumir el mapa 609 ya calculado.
    if include_color:
        d, parts, detail = decide(a, f, args, parts, mode, curves["red"])
    else:
        d, parts, detail = decide(a, f, args, parts, mode)
    info = {
        **detail,
        "decision621": "con cifra" if np.isfinite(a["b"][0]) else "sin cifra",
        "dispersionRelojes_s": float(f["dt"][0]),
        "interpretacion": "El desacuerdo entre redes no es un intervalo de confianza.",
    }
    if np.isfinite(d):
        return float(d), color, parts[0], None, info
    return None, color, parts[0], "No se confirma un cruce en los primeros 8 s", info


def write_components(path, z, parts):
    actual = z[20:, :13, 0].mean(1)
    with path.open("x", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(
            [
                "tiempo_s",
                "observado",
                "tejido_estimado",
                "entorno_estimado",
                "procesado_estimado",
                "residuo",
            ]
        )
        for i, (x, s) in enumerate(zip(actual, parts, strict=True)):
            w.writerow([i / 10, x, *s, x - s.sum()])


def analyze(doc, release_us, mode=CURRENT, csv_file=None, components=None):
    if mode not in MODES:
        raise ValueError("Modo desconocido")
    return analyze_with(doc, release_us, mode, csv_file, components, predict, "Red 624")


def analyze_with(doc, release_us, mode, csv_file, components, predictor, source):
    if not isinstance(doc, dict):
        raise TypeError("Se requiere el JSON de Directa 570")
    paths = [x.resolve() for x in (csv_file, components) if x is not None]
    if len(set(paths)) != len(paths):
        raise ValueError("Usa archivos diferentes para zonas y componentes")
    if any(p.exists() for p in paths):
        raise FileExistsError("Elige archivos nuevos para exportar")
    z, q, pos, why = signals(doc, release_us)
    t = color = parts = info = None
    if not why:
        t, color, parts, why, info = predictor(z, q, pos, mode)
    result = {
        "lector": mode,
        "estado": "sin cifra" if t is None else "estimación experimental",
        "T90_s": t,
        "cercaDe8": None if t is None else t >= NEAR,
        "retiradaUS": release_us,
        "relojes": info,
        "uso": NOTICE,
    }
    if why:
        result["motivo"] = str(why)
    if csv_file is not None and color is not None:
        export(csv_file, z, color)
        result["contrastesExportados"] = 101 * 13
        result["origenColor"] = "Reconstrucción por zona de la red 609 de 612R"
    if components is not None and parts is not None:
        write_components(components, z, parts)
        result["origenComponentes"] = (
            f"{source}. Contraste medio de 13 zonas en 22·Δlog(R/G). El entorno incluye iluminación, reflejos, movimiento y ruido."
        )
        result["muestrasComponentes"] = 101
    return result


def main(default=CURRENT, modes=MODES, analyze_one=analyze):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archivo", type=Path)
    cli.add_argument("--retirada-us", type=int, required=True)
    cli.add_argument("--modo", default=default, choices=modes)
    cli.add_argument("--guardar-color", type=Path)
    cli.add_argument("--guardar-componentes", type=Path)
    cli.add_argument("--referencia-s", type=float)
    args = cli.parse_args()
    try:
        doc = json.loads(args.archivo.read_bytes())
        result = analyze_one(
            doc,
            args.retirada_us,
            args.modo,
            args.guardar_color,
            args.guardar_componentes,
        )
        print(
            json.dumps(
                audit(result, args.referencia_s),
                ensure_ascii=False,
                allow_nan=False,
                indent=2,
            )
        )
    except (OSError, TypeError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
