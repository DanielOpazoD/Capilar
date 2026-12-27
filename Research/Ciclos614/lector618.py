"""Lector pasivo por toma de Directa 570 con contraste de relojes."""

import argparse
import json
from pathlib import Path

import numpy as np
from decision611 import decide
from lector601 import audit
from lector607 import evidence607
from lector612 import NOTICE, export
from medicion601 import NEAR
from nativo594 import read as signals
from reconstruir610 import restore

from camara619 import adjust, partial
from decision617 import MODES as INITIAL
from decision617 import read
from decision621 import restrict
from inferir616 import predict as network

CAMERA = ("619", "619B", "620", "621", "621S")
MODES = INITIAL + CAMERA


def predict(z, q, pos, mode="621"):
    base = evidence607(z, q, pos)
    if base is None:
        return None, None, "La señal no supera los controles de entrada", None
    t, s, v, _, _ = base
    o, curves = restore(z[None], q[None], pos[None])
    clean = curves["red"][0]
    if not v[0]:
        return None, clean, "Calidad, duración o concordancia insuficientes", None
    n = network(z[None], q[None], pos[None], camera=mode in CAMERA)
    original = read(t, s, v, o, n, "618" if mode in CAMERA else mode)
    baseline = decide(t, s, v, o, "612R")
    if mode in ("620", "621", "621S"):
        value = partial(original, n["camera"])
        if mode != "620":
            value = restrict(baseline, value, o, n, mode)
        d = value[0]
    elif mode in CAMERA:
        d = adjust(original, n["camera"], broad=mode == "619B")[0]
    else:
        d = original[0]
    prior = baseline[0]
    annotation = {
        "decisionAnterior": "con cifra" if np.isfinite(prior) else "sin cifra",
        "dispersionRelojes_s": float(n["dt"][0]),
        "interpretacion": "La dispersión entre tres redes no es un intervalo de confianza.",
    }
    if mode in CAMERA and np.isfinite(d):
        annotation["ajusteCamara_s"] = float(d - original[0])
    if not np.isfinite(d):
        return (
            None,
            clean,
            "Evidencia insuficiente de recuperación en la ventana de 8 s",
            annotation,
        )
    return float(d), clean, None, annotation


def analyze(doc, release_us, mode="621", csv_file=None):
    if mode not in MODES:
        raise ValueError("Modo desconocido")
    if not isinstance(doc, dict):
        raise TypeError("Se necesita el JSON de Directa 570")
    z, q, pos, why = signals(doc, release_us)
    t = clean = info = None
    if not why:
        t, clean, why, info = predict(z, q, pos, mode)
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
    if csv_file is not None and clean is not None:
        export(csv_file, z, clean)
        result["contrastesExportados"] = 101 * 13
        result["origenColor"] = "Reconstrucción por zona de la red 609 de 612R"
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archivo", type=Path)
    cli.add_argument("--retirada-us", type=int, required=True)
    cli.add_argument("--modo", default="621", choices=MODES)
    cli.add_argument("--guardar-color", type=Path)
    cli.add_argument("--referencia-s", type=float)
    args = cli.parse_args()
    try:
        record = analyze(
            json.loads(args.archivo.read_bytes()),
            args.retirada_us,
            args.modo,
            args.guardar_color,
        )
        print(
            json.dumps(
                audit(record, args.referencia_s),
                ensure_ascii=False,
                allow_nan=False,
                indent=2,
            )
        )
    except (OSError, TypeError, ValueError) as exc:
        cli.error(str(exc))
