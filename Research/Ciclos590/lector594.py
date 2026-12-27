"""Lectura de investigación sin conexión, para una exportación Directa 570."""

import argparse
import json
from pathlib import Path

import numpy as np

from nativo594 import read as strict
from nativo594b import read as partial
from optica590 import observe


def analyze(doc, release_us, flexible=False):
    result = {
        "estado": "sin cifra",
        "T90_s": None,
        "experimental": True,
        "retiradaUS": release_us,
    }
    z, q, pos, reason = (partial if flexible else strict)(doc, release_us)
    if reason:
        return dict(result, motivo=reason)
    try:
        x = observe(z, q, pos, partial=flexible)[None]
    except ValueError as exc:
        return dict(result, motivo=str(exc))
    from observacion576 import features

    from comparar590 import baseline
    from decision593 import RULE, candidate, decisions
    from inferir591 import predict

    n = int(np.isfinite(z[:, :13]).all((0, 2)).sum())
    base = np.array([np.nan])
    if n == 13:
        largo = features(z, q, pos)[None]
        base, _ = baseline(largo[:, :81], largo)
    # Nunca se ejecuta la cuarta familia con datos de cámara.
    pred = np.zeros((1, 4, 4, 13))
    for arm in (0, 1, 2):
        pred[:, arm] = predict(x, arm)
    c = candidate(x, pred)
    cut = json.loads(RULE.read_text())["corte"]
    out = decisions(c, base, cut)

    def number(v):
        return round(float(v[0]), 4) if np.isfinite(v[0]) else None

    result.update(
        centros=n,
        testigos=8,
        giro=bool(np.isfinite(pos).all()),
        dispersion_s=number(c["spread"]),
        deriva=number(c["drift"]),
        base582_s=number(base),
        expansionExperimental_s=number(out["expansion"]),
    )
    result["revision_s"] = number(out["revision"])
    result["T90_s"] = number(out["union"])
    result["uso"] = "Investigación sin validación clínica"

    if result["T90_s"] is not None:
        result["estado"] = "estimación experimental"
    else:
        result["motivo"] = "Falta confirmación óptica y temporal"
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archivo", type=Path)
    cli.add_argument(
        "--retirada-us",
        type=int,
        required=True,
        help="cameraUS del primer movimiento de retirada, en microsegundos",
    )
    cli.add_argument(
        "--parcial",
        action="store_true",
        help="Ensayo secundario de 10 a 13 zonas fijas",
    )
    a = cli.parse_args()
    print(
        json.dumps(
            analyze(json.loads(a.archivo.read_bytes()), a.retirada_us, a.parcial),
            ensure_ascii=False,
            indent=2,
            allow_nan=False,
        )
    )
