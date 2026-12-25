"""Candidato de laboratorio, sin activar en la app. Se abstiene ante un centro ambiguo."""

import argparse, json
from pathlib import Path
import numpy as np
from contacto546 import HERE, estimate
from comparador550 import indicators
from lector544 import cuts
from sellar544 import verify
from sensor534 import read
from malla545 import extract
from canales547 import maps
from decision550 import evidence, decide
from inferir543 import predict as baseline
from inferir550 import predict
from portar550 import portable


def study(video):
    t = video[2]
    if not 2.12 <= t[-1] <= 5.0 or np.any(abs(np.diff(t) - 1 / 30) > 0.009):
        return {"t90": None, "motivo": "Se requiere el protocolo corto a 30 fps"}
    x, m, raw, d, _ = extract(*video)
    n = np.flatnonzero(x[:, 140] > 0)
    if (
        m["onset"] < 0.55
        or m["quality"] < 4
        or m["veto"]
        or m["confidence"] < 0.9
        or m["second"] > 0.05
    ):
        return {"t90": None, "motivo": "Retirada o identidad del tejido dudosa"}
    if (
        len(n) < 19
        or np.any(np.diff(n) != 1)
        or n[0] != 0
        or not 1.2 <= x[n[-1], 140] <= 2.4
    ):
        return {"t90": None, "motivo": "Ventana incompleta o fuera del intervalo corto"}
    anchor = estimate(portable(), x[None], raw[None], d[None])
    a = maps(x[None], raw[None], anchor)
    prev = np.array([indicators(x, m, baseline(x[None])[0], cuts())])
    pred = predict(a)
    ev = evidence(a, pred, prev, [m])
    y = decide(ev, json.loads((HERE / "Ajuste550.json").read_text())["cut"])[0]
    return dict(
        t90=float(y) if np.isfinite(y) else None,
        origen=float(m["onset"]),
        motivo="Sin confirmar"
        if np.isnan(y)
        else ("544" if np.isfinite(prev[0, 0]) else "Rescate 550"),
        zonas=int((anchor[0, :, 2] > 0).sum()),
    )


def analyze(path):
    verify()
    from evaluar550 import seal

    if seal() != json.loads((HERE / "Sello550.json").read_text()):
        raise ValueError("Sello distinto")
    return {"uso": "Exclusivo de investigación", **study(read(path))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    print(
        json.dumps(
            analyze(parser.parse_args().video),
            allow_nan=False,
            ensure_ascii=False,
            indent=2,
        )
    )
