"""Lector experimental para fragmentos verticales de 30 Hz. Una decisión, hasta 8 s."""

import argparse
import json
from pathlib import Path

import numpy as np
from camara558 import J, T, extract, prev
from decision561 import decide as prior
from densidad561 import increments
from lecturas561 import measure
from nivel552 import IX, fixed, observations
from optica559 import features
from secuencia560 import clip

from arbitro567 import decide
from banco565 import USED
from huella565 import project
from lectura566 import predict

NOTICE = "Investigación con datos sintéticos. Sin validación clínica."


def read(x, old, ab, meta, end):
    d = dict(old=old, ab=ab, m=meta)
    u = clip(x, end)
    p = measure(d, u[:, :, :120], end)
    p.update(prior(p))
    e = {k: p[k] for k in USED}
    e.update(predict(u))
    return decide(e)


def analyze(video):
    result = dict(uso=NOTICE, t90=None)
    a, b, d, _, meta, tiles = extract(video)
    remaining = video[2][-1] - meta["onset"]
    result["segundosDisponibles"] = round(float(remaining), 3)
    if (
        meta["onset"] < 0.55
        or meta["quality"] < 4
        or meta["veto"]
        or meta["confidence"] < 0.90
        or meta["second"] > 0.05
    ):
        return dict(result, estado="Tejido o retirada incierta")
    if remaining < 8 - 1e-5:
        return dict(result, estado="Faltan cuadros para la decisión a los 8 s")
    if not np.allclose(a[IX[J], 140], T, atol=0.018):
        return dict(result, estado="Frecuencia incompleta")
    x = a[None]
    raw = b[None]
    ab = fixed(x, raw, d[None])
    z = features(x, raw, ab, tiles[None])
    u = increments(x, raw, ab, z)
    v = project(x, raw, ab, u)
    r = read(v, observations(x, raw, ab), ab, [meta], np.array([8.0]))
    valid = np.isfinite(r["pred568"][0])
    return dict(
        result,
        estado="Candidato de investigación" if valid else "Cruce sin confirmar",
        candidatoExperimental=float(r["pred568"][0]) if valid else None,
    )


if __name__ == "__main__":
    from examen568 import verify

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archivo", type=Path)
    a = p.parse_args()
    verify()
    try:
        try:
            video = prev.frames(a.archivo)
        except ValueError:
            from sensor534 import read as short

            video = short(a.archivo)
            if video[2][-1] > 5 or np.max(abs(np.diff(video[2]) - 1 / 30)) > 0.009:
                raise ValueError("Cadencia irregular")
        result = analyze(video)
    except ValueError as exc:
        result = dict(uso=NOTICE, t90=None, estado=str(exc))
    print(json.dumps(result, allow_nan=False, ensure_ascii=False))
