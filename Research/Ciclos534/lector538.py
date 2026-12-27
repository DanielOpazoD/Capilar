"""Lector experimental para maniobras cortas que comienzan durante la presión."""

from pathlib import Path
import json, argparse
import numpy as np
from rutas538 import HERE
from sensor534 import read
from malla535 import sample
from decision538 import decide
from optica538 import optical, score


def limits():
    return json.loads((HERE / "Desarrollo538.json").read_text())["cuts"]


def single(a, m, p):
    ids = np.flatnonzero(a[:, 140])
    if not len(ids):
        return None
    n = ids[-1] + 1
    v = optical(a, n)
    if v is None:
        return None
    return np.r_[
        v,
        score(v[None])[0],
        p[:, n - 1].flatten(),
        p[:, n - 7].flatten(),
        p[:, n - 13].flatten(),
        a[n - 1, 140],
        m["quality"],
        m["onset"],
    ]


def analyze(path):
    from sellar538 import verify
    from inferir537 import predict

    verify()
    video = read(path)
    if not 2.12 <= video[2][-1] <= 7.1:
        return dict(t90=None, reason="Fuera del protocolo corto")
    a, m = sample(*video)
    p = predict(a[None])[0]
    v = single(a, m, p)
    if v is None:
        return dict(t90=None, reason="Ventana incompleta")
    n = int((a[:, 140] > 0).sum())
    stable = int((np.min(a[7:n, 99:124], 0) > 0.35).sum())
    out = decide(v, limits())
    return dict(
        t90=out["538"],
        onset=m["onset"],
        posterior=video[2][-1] - m["onset"],
        center=m["center"],
        n=n,
        stableZones=stable,
        usable=v[9],
        agreement=v[7],
        tracking=v[8],
        reason="estimación experimental"
        if out["538"]
        else "sin confirmar · " + out["reason"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, required=True)
    print(
        json.dumps(
            analyze(parser.parse_args().video),
            ensure_ascii=False,
            indent=2,
            default=float,
        )
    )
