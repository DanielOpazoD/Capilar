"""Lectura experimental con los mismos motores y un comentario probabilístico separado."""

import argparse
import json
from pathlib import Path
from zipfile import BadZipFile

import numpy as np
from banco596 import spatial
from decision598 import GROUPS, criterion
from fisica598 import optics
from nativo594 import read

from confianza601 import CLASSES, active_valid, calibrated, passive, teacher
from medicion601 import NEAR, scalar

NOTICE = (
    "Investigación. Probabilidades condicionadas a la mezcla simulada. "
    "Pueden fallar con otra cámara o iluminación. Sin validación clínica."
)


def missing(model, why):
    return {
        "lector": model,
        "T90_s": None,
        "cercaDe8": None,
        "estado": str(why),
        "probabilidadSimulada": None,
        "uso": NOTICE,
    }


def describe(model, signal):
    x, d, v, _ = signal
    if len(v) != 1 or not v[0]:
        return missing(model, "Señal incompleta")
    # La decisión ya está fijada antes de consultar el calibrador.
    t = float(d[0]) if np.isfinite(d[0]) else None
    out = missing(model, "sin cifra" if t is None else "estimación experimental")
    if t is not None:
        out.update(T90_s=t, cercaDe8=bool(t >= NEAR))
    if np.isfinite(x).all():
        p = calibrated(model, x, v)[0]
        out["probabilidadSimulada"] = {
            "tejido": float(1 - p[3]),
            **{a: float(b) for a, b in zip(CLASSES, p, strict=True)},
        }
    return out


def camera(doc, release_us):
    z, q, pos, why = read(doc, release_us)
    if why:
        return missing("600", why)
    from inferir597 import predict

    x = spatial(z, q, pos)[None]
    p = np.concatenate([predict(x, i) for i in GROUPS[criterion()["grupo"]]], axis=1)
    return describe("600", passive(p, optics(x)))


def lights(times, light, bright):
    for x, shape in [(times, (101,)), (light, (101, 12)), (bright, (101, 4))]:
        if (
            not isinstance(x, np.ndarray)
            or x.dtype.kind not in "fiu"
            or x.shape != shape
        ):
            return missing("588B", "Señal incompleta")
    if not np.allclose(times, np.arange(101) / 10, atol=1e-5, rtol=0):
        return missing("588B", "Se necesitan 10 segundos desde la retirada")
    v = active_valid(light[None].astype(float), bright[None].astype(float))
    if not v[0]:
        return missing("588B", "Señal incompleta o fuera de escala")
    from maestro597 import teach

    z = teach(light[None].astype("f"), bright[None].astype("f"))
    return describe("588B", teacher(z, v))


def analyze(path, release_us=None):
    path = Path(path)
    if path.suffix.lower() == ".json":
        try:
            doc = json.loads(path.read_bytes())
        except (OSError, ValueError):
            return missing("600", "Archivo JSON ilegible")
        return camera(doc, release_us)
    if path.suffix.lower() != ".npz":
        raise ValueError(
            "Usar una exportación JSON de Directa 570 o un NPZ de dos luces."
        )
    try:
        with np.load(path, allow_pickle=False) as f:
            signal = [f[k] for k in ("tiempo", "luz", "brillo")]
    except (OSError, ValueError, KeyError, TypeError, EOFError, BadZipFile):
        return missing("588B", "Archivo de señales ilegible")
    return lights(*signal)


def audit(result, reference=None):
    # Referencia externa opcional, disponible únicamente después de la lectura.
    if reference is not None and not (0 < reference <= 8):
        raise ValueError("El cruce de referencia debe estar en (0,8] s")
    t = result["T90_s"]
    return {
        **result,
        "evaluacionTemporal": scalar(reference, t)
        if reference is not None and t is not None
        else None,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archivo", type=Path)
    cli.add_argument(
        "--retirada-us",
        type=int,
        help="Instante del inicio de la retirada para Directa 570",
    )
    cli.add_argument(
        "--referencia-s",
        type=float,
        help="Solo para evaluar una llegada ya fechada en (0,8] s",
    )
    a = cli.parse_args()
    if a.archivo.suffix.lower() == ".json" and a.retirada_us is None:
        cli.error("El JSON requiere --retirada-us")
    try:
        result = audit(analyze(a.archivo, a.retirada_us), a.referencia_s)
    except ValueError as err:
        cli.error(str(err))
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
