"""Consulta de los mismos perfiles sintéticos que en 448, con control del emparejamiento."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import shutil
import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos450"
PREV = WORK.parent / "ciclos444"


def verify():
    data = PREV / "nube/banco448.npz"
    card = json.loads((HERE / "nube/matrices.json").read_text())
    assert sha256(data.read_bytes()).hexdigest() == card["input"]
    checks = {}
    for bank in (418, 424, 430):
        root = HERE.parent / f"Ciclos{bank - 4}"
        with (root / f"Evaluacion{bank}.csv").open() as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 960
        for a, b in zip(rows[::2], rows[1::2], strict=True):
            assert (a["crf"], b["crf"]) == ("18", "28")
            assert all(
                a[k] == b[k]
                for k in ("seed", "case", "family", "T", "motion", "light", "limit")
            )
        checks[bank] = len(rows) // 2
    with np.load(data, allow_pickle=False) as f:
        for group in ("entrena", "verifica"):
            y = f[group + "_label"]
            assert y.shape[1] == 47
            pairs = y[y[:, 0] > 0]
            assert (pairs[::2, 8] == 0).all() and (pairs[1::2, 8] == 1).all()
            assert np.array_equal(pairs[::2, 9:], pairs[1::2, 9:])
    (WORK / "nube").mkdir(exist_ok=True, parents=True)
    dst = WORK / "nube/banco452.npz"
    if not dst.exists():
        shutil.copyfile(data, dst)
    assert sha256(dst.read_bytes()).hexdigest() == card["input"]
    return checks


if __name__ == "__main__":
    print(verify())
