"""Prototipo posterior. Una contradicción anatómica provoca abstención."""

import argparse, json
from pathlib import Path
from hashlib import sha256
from lector538 import analyze
from identidad538 import identity
from sensor534 import read
from rutas538 import HERE


def review(path):
    for line in (HERE / "Veto538.sha256").read_text().splitlines():
        h, name = line.split()
        if sha256((HERE / name).read_bytes()).hexdigest() != h:
            raise ValueError("Cambio del veto anatómico")
    out = analyze(path)
    if out["t90"] is None:
        return out
    from malla535 import anchor

    _, f, t = read(path)
    i, j, x, y, r, q = anchor(f, t)
    d = identity(f, t, dict(onset=out["onset"], center=out["center"], rad=r / 108))
    if d["veto"]:
        out.update(
            t90=None,
            reason="Desacuerdo entre el extremo del guante y el tejido seguido",
        )
    out["identity"] = d
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--video", type=Path, required=True)
    print(
        json.dumps(
            review(p.parse_args().video), indent=2, ensure_ascii=False, default=float
        )
    )
