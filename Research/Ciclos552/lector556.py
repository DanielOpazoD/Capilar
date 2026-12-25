"""Lector experimental para video vertical a 30 fps que comienza durante la presión."""

import argparse
import json
from pathlib import Path

import numpy as np

from archivo556 import clip_base, prior
from campos552 import SAMPLES, frames, track
from decision556 import decide
from dinamica554 import indicators
from inferir556 import predict
from nivel552 import T, trace, truncate
from politica556 import verify


def measure(video, mode="auto"):
    x, m, r, d, _ = track(video)
    if (
        m["onset"] < 0.55
        or m["quality"] < 4
        or m["veto"]
        or m["confidence"] < 0.90
        or m["second"] > 0.05
    ):
        return dict(t90=None, estado="identidad o inicio incierto")
    duration = video[-1][-1] - m["onset"]
    if duration < 1.2:
        return dict(t90=None, estado="observación insuficiente")
    if mode == "auto":
        mode = "corto" if duration <= 2.4 else "extendido"
    if mode == "corto" and duration > 2.4:
        raise ValueError("Ventana larga")
    pick = np.r_[np.arange(66), SAMPLES[28:] - 7]
    y = x[None, pick]
    q = r[None, pick]
    z, anchor = trace(y, q, d[None])
    z = truncate(z, [min(duration, 8)])
    mask = T <= min(duration, 8) + 1e-5
    if not np.all(z[0, mask, -1]):
        return dict(t90=None, estado="cadencia discontinua")
    if mode == "corto":
        a, b = clip_base(y, q, np.asarray([duration]))
        base = prior(a, b, anchor, [m])
    else:
        base = np.full((1, 16), np.nan)
    ev = indicators(z, anchor, [m], predict(z))
    ans = decide(ev, base, mode)
    value = ans["pred"][0]
    measured = np.isfinite(value)
    # El control de equivalencia puede confirmarse bastante después del cruce.
    # Fecha del inicio del tramo, no fin del período de comprobación.
    onset = None
    if ev["equivalent"][0]:
        onset = float(T[np.searchsorted(T, ev["end"][0] - 0.8 - 1e-6)])
    state = "T90 confirmado en el laboratorio" if measured else "final sin confirmar"
    return dict(
        t90=float(value) if measured else None,
        estado=state,
        retirada=float(m["onset"]),
        motor=str(ans["reason"][0]),
        observado=float(ev["end"][0]),
        inicioVentanaEstable=onset,
        metodo=mode,
        soporte=int((anchor[0, :, 2] > 0).sum()),
    )


def analyze(path):
    from contacto546 import HERE as earlier
    from evaluar550 import seal
    from sellar544 import verify as previous
    from sensor534 import read

    previous()
    if seal() != json.loads((earlier / "Sello550.json").read_text()):
        raise ValueError("Base modificada")
    verify()
    try:
        try:
            video = frames(path)
        except ValueError:
            # El MOV puede incluir duplicados que el lector histórico omitía.
            video = read(path)
            if video[-1][-1] > 5.0 or np.max(abs(np.diff(video[-1]) - 1 / 30)) > 0.009:
                raise ValueError("Se necesita una cadencia próxima a 30 fps")
        out = measure(video)
    except ValueError as e:
        out = dict(t90=None, estado=str(e))
    return dict(uso="Investigación, sin validación clínica", **out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    print(
        json.dumps(
            analyze(parser.parse_args().path), ensure_ascii=False, allow_nan=False
        )
    )
