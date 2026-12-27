"""Ensayo secundario de cobertura simultánea, separado del lector y de la selección."""

from bancos132 import CACHE, ROOT, names, NEW, past, folder, read, write
import numpy as np
from math import ceil


def inputs(k, dev):
    tag = {"137": "", "131": "", "deriva": "Deriva", "estres": "Estres"}
    name = (past.names if dev else names)[k]
    path = past.ROOT / "r131" if dev else ROOT / "r137"
    rows = [
        r
        for r in read(path / ("Lecturas" + tag[name] + ".json"))
        if r["idx"] is not None
    ]
    ref = (past.CACHE if dev else CACHE) / "luz" / (name + ".npz")
    with np.load(ref) as f:
        bykey = {v: i for i, v in enumerate(f["keys"])}
        ix = [bykey[r["key"]] for r in rows]
        valid = f["canonical"][ix, 0] > 0.1
        targets = f["d"][ix][:, [23, 25, 29]]
    with np.load(folder(k) / "134.npz") as f:
        q = f["q"][:, 21, 1:]
    assert len(q) == len(rows) and np.isfinite(targets).all()
    hands = np.asarray([r["seed"] for r in rows])
    slow = np.array([6 <= (r["T"] or 0) < 8 for r in rows])
    # Una mano aporta un solo máximo incluso si contiene varias intervenciones.
    score = np.maximum(q[:, :, 0] - targets, targets - q[:, :, 2])
    return hands, score, q[:, :, 2] - q[:, :, 0], valid, slow


def worst(hands, score, eligible):
    return np.array(
        [score[(hands == h) & eligible].max() for h in np.unique(hands[eligible])]
    )


def calibrate():
    result = {}
    for k, n in zip(past.NEW, NEW, strict=True):
        h, s, _, ok, _ = inputs(k, True)
        a = worst(h, s, ok)
        rank = ceil(0.8 * (len(a) + 1))
        result[names[n]] = dict(
            n=len(a), rank=rank, slack=float(max(0.0, np.sort(a)[rank - 1]))
        )
    write(ROOT / "r135/Calibracion.json", result)


def test():
    calibration = read(ROOT / "r135/Calibracion.json")
    result = {}
    for k in NEW:
        h, s, width, ok, slow = inputs(k, False)
        slack = calibration[names[k]]["slack"]

        def evaluate(sel):
            a = worst(h, s, sel)
            return dict(
                n=len(a),
                raw=int((a <= 0).sum()),
                adjusted=int((a <= slack).sum()),
                width=float(width[sel].mean()),
                adjustedWidth=float(width[sel].mean() + 2 * slack),
            )

        result[names[k]] = dict(all=evaluate(ok), middle=evaluate(slow & ok))
    write(ROOT / "r137/Bandas.json", result)


if __name__ == "__main__":
    import sys

    test() if "--final" in sys.argv else calibrate()
