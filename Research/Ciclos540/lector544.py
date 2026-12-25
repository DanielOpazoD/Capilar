"""Lectura experimental de un video vertical que comienza durante la compresión."""

import argparse, json
from pathlib import Path
import numpy as np
from rutas544 import HERE
from sensor534 import read
from zonas542 import sample
from analisis544 import measure
from decision544 import choose


def cuts():
    return json.loads((HERE / "Desarrollo544.json").read_text())["cuts"]


def analyze(path):
    video = read(path)
    if not 2.12 <= video[2][-1] <= 7.1:
        return dict(t90=None, reason="Fuera del protocolo corto")
    x, m, _ = sample(*video)
    m.update(post=float(video[2][-1] - m["onset"]), pre=m["onset"])
    if m["post"] < 0.88 or np.count_nonzero(x[:, 140]) < 19:
        return dict(t90=None, reason="Tiempo insuficiente")
    row = measure(x[None], [m])[0, 0]
    t, why = choose(row, cuts())
    return dict(
        t90=float(t) if np.isfinite(t) else None,
        reason=why,
        onset=m["onset"],
        available=m["post"],
        center=m["center"] if why != "contacto" else None,
        candidate=m["center"],
        prior=m["prior"],
        concentration=m["confidence"],
        alternative=m["second"],
        stable=int(round(25 * row[122])),
        identity=float(row[118]),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--video", type=Path, required=True)
    print(json.dumps(analyze(ap.parse_args().video), indent=2, ensure_ascii=False))
