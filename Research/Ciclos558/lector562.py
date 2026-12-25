"""Lector local de laboratorio para video vertical a 30 fps. No usar en decisiones clínicas."""

import argparse
import json
from pathlib import Path

import numpy as np
from nivel552 import IX, fixed, observations

from camara558 import J, T, extract, prev
from decision561 import decide
from densidad561 import increments
from lecturas561 import measure
from optica559 import ambient, features
from sellar562 import verify

NOTICE = "Investigación con simulaciones, sin validación clínica"


def measure_video(video, cut=8):
    if cut not in (6, 7, 8):
        raise ValueError("Corte no previsto")
    a, b, d, _, m, tiles = extract(video)
    available = video[2][-1] - m["onset"]
    support = ambient(tiles[None])[1][0]
    valid = T <= min(cut, available) + 1e-5
    result = dict(
        uso=NOTICE,
        t90=None,
        observado=round(min(available, cut), 3),
        instantes=int(valid.sum()),
        conFondo=int((support[valid] > 0).sum()),
    )
    if (
        m["onset"] < 0.55
        or m["quality"] < 4
        or m["veto"]
        or m["confidence"] < 0.90
        or m["second"] > 0.05
    ):
        return dict(result, estado="Identidad del tejido o retirada incierta")
    if available < cut - 1e-5:
        return dict(result, estado="Duración insuficiente para el corte previsto")
    x = a[None].copy()
    raw = b[None]
    ab = fixed(x, raw, d[None])
    old = observations(x, raw, ab)
    if not np.allclose(x[0, IX[J][valid], 140], T[valid], atol=0.018):
        return dict(result, estado="Faltan muestras en el intervalo")
    # La matriz tendrá longitud fija, pero el lector excluye todo lo posterior al corte.
    x[0, IX[J][~valid], 140] = T[~valid]
    z = features(x, raw, ab, tiles[None])
    seq = increments(x, raw, ab, z)
    e = measure(dict(m=[m], ab=ab, old=old), seq, np.asarray([float(cut)]))
    a = decide(e)
    value = a["pred"][0]
    if np.isfinite(value):
        result.update(t90=float(value), estado="Candidato de investigación")
    else:
        result.update(estado="Cruce sin confirmar", motivo=str(a["reason"][0]))
    return result


def analyze(path, cut=8):
    verify()
    try:
        try:
            video = prev.frames(path)
        except ValueError:
            from sensor534 import read

            video = read(path)
            if video[2][-1] > 5 or np.max(abs(np.diff(video[2]) - 1 / 30)) > 0.009:
                raise ValueError("Se necesita una cadencia próxima a 30 fps")
        return measure_video(video, cut)
    except ValueError as e:
        return dict(uso=NOTICE, t90=None, estado=str(e))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--corte", choices=[6, 7, 8], default=8, type=int)
    args = parser.parse_args()
    print(
        json.dumps(analyze(args.video, args.corte), ensure_ascii=False, allow_nan=False)
    )
