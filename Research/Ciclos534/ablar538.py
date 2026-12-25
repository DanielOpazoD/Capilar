"""Ensayo de sensibilidad en las mismas tomas. Congelar posiciones sin alterar indicadores de seguimiento."""

import json
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import numpy as np
from rutas538 import WORK
from extraer536 import GROUPS, root
from sensor534 import read
from malla535 import sample


def frozen(*args):
    return np.zeros((33, 2), "f"), [0.0] * 5


def one(s):
    f = WORK / f"features/{s}.npz"
    with np.load(f) as z:
        meta = json.loads(str(z["meta"]))
        x = z["x"]
    b = root(s)
    rows = json.loads((b / f"meta/{s}.json").read_text())
    with patch("malla535.mesh", frozen):
        for i, (r, m) in enumerate(zip(rows, meta)):
            assert r["key"] == m["key"]
            h = round(r["start"] * 30)
            lo = h - round(m["pre"] * 30)
            a, v = sample(*read(b / "clips" / (r["key"] + ".mp4"), lo, h + 150))
            assert v["onset"] == m["onset"] and (x[i, :, 140] == a[:, 140]).all()
            x[i, :, :132] = a[:, :132]
            x[i, :, 137:140] = a[:, 137:140]
    np.savez_compressed(WORK / f"fija/{s}.npz", x=x)
    return s


if __name__ == "__main__":
    (WORK / "fija").mkdir(exist_ok=True)
    with ProcessPoolExecutor(6) as pool:
        for s in pool.map(one, [s for g in ["test", "t2", "t3"] for s in GROUPS[g]]):
            print(s)
