"""Reloj para una exportación de Directa 570. No recibe la etiqueta del caso ni otra toma."""

import argparse
import json
from pathlib import Path

import numpy as np
from confianza601 import calibrated
from lector601 import audit
from medicion601 import NEAR
from nativo594 import read

from decision605 import rules, signals
from decision607 import CUTS, score607
from extraer602 import capture, original
from trayectoria603 import trace

MODES = ("606", "606S", "607", "607S")
NOTICE = "Investigación en simulación. Las probabilidades de 601 pueden fallar con otra iluminación. Sin validación clínica."


def evidence607(z, q, pos, mode="607"):
    """Señal previa al umbral, compartida por los lectores retrospectivos."""
    from experto604 import features
    from experto604 import predict as expert
    from pares607 import predict as compare
    from red604 import predict as neural

    # El contrato interno de todas las entradas analizadas es float32.
    z, q, pos = (np.asarray(a, dtype="f").astype(float) for a in (z, q, pos))
    a = capture(z, q, pos)[None]
    r = original(a[:, :, :32])
    c = trace(z)[None]
    if not r["valid"][0]:
        return None
    p = expert(features(a, c, r))
    votes = np.zeros((1, 4, 3, 9), "f")
    # No se ejecutan las ramas de ablación ni los grupos con peso cero.
    rule = rules()["selectivo" if mode == "606S" else "general"]
    for i in np.flatnonzero(rule["mix"]):
        votes[:, i] = neural(a, c, r["f"], i)
    if mode in CUTS:
        t, sc, v = score607(r, votes, p, compare(a, c, r["f"]))
        cut = CUTS[mode]
    else:
        t, sc, v, _ = signals(r, votes, p, rule)
        cut = rule["cut"]
    return t, sc, v, cut, r


def predict_signal(z, q, pos, mode):
    raw = evidence607(z, q, pos, mode)
    if raw is None:
        return None, None, None
    t, sc, v, cut, r = raw
    info = calibrated("600", r["f"][:, :18], r["valid"])[0]
    prob = {"tejido": float(1 - info[3]), "cruce": float(info[0])}
    if not v[0]:
        return (
            None,
            prob,
            "Señal, concordancia o duración fuera de los criterios de lectura",
        )
    if not (sc[0] > cut):
        return None, prob, "La evidencia de recuperación a tiempo es insuficiente"
    return float(t[0]), prob, None


def analyze(doc, release_us, mode):
    if mode not in MODES:
        raise ValueError("Lector desconocido")
    out = {
        "lector": mode,
        "estado": "sin cifra",
        "T90_s": None,
        "cercaDe8": None,
        "retiradaUS": release_us,
        "probabilidadSimulada601": None,
        "uso": NOTICE,
    }
    z, q, pos, reason = read(doc, release_us)
    if reason:
        return {**out, "motivo": reason}
    t, prob, why = predict_signal(z, q, pos, mode)
    out.update(probabilidadSimulada601=prob)
    if t is None:
        out["motivo"] = why or "Señal inválida"
    else:
        out.update(estado="estimación experimental", T90_s=t, cercaDe8=t >= NEAR)
    return out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archivo", type=Path)
    cli.add_argument(
        "--retirada-us",
        type=int,
        required=True,
        help="cameraUS al iniciarse el movimiento de retirada",
    )
    cli.add_argument("--modo", choices=MODES, required=True)
    cli.add_argument(
        "--referencia-s",
        type=float,
        help="Solo para comparar después de emitir la predicción",
    )
    a = cli.parse_args()
    try:
        doc = json.loads(a.archivo.read_bytes())
        if not isinstance(doc, dict):
            raise TypeError("Se requiere Directa 570 en formato JSON")
        result = audit(analyze(doc, a.retirada_us, a.modo), a.referencia_s)
    except (OSError, TypeError, ValueError) as e:
        cli.error(str(e))
    print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
