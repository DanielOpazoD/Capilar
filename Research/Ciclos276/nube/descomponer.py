"""Análisis exploratorio posterior a 276. Distingue errores comunes y diferenciales de cada par."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comprobar import HERE, read, sha
from inferir276 import juntos


def compare(errors, mask):
    # e1 y e2 son errores de déficit en cruce y control. La identidad exacta en
    # error cuadrático permite atribuir la variación sin asumir independencia.
    a, b = errors[:, 0][mask], errors[:, 1][mask]
    center = (a + b) / 2
    half_gap = (b - a) / 2
    total = np.mean((a**2 + b**2) / 2)
    common = np.mean(center**2)
    contrast = np.mean(half_gap**2)
    np.testing.assert_allclose(common + contrast, total, rtol=1e-12)
    return dict(
        windows=int(mask.sum()),
        common=float(common),
        differential=float(contrast),
        total=float(total),
        meanShift=float(center.mean()),
        sharedPart=float(common / total),
    )


def evaluate(path):
    digest = sha(path)
    assert digest == read(HERE / "matrices.json")["input"]
    with np.load(path, allow_pickle=False) as f:
        x, y = f["verifica_x"], f["verifica_label"].astype(float)
    pos = np.flatnonzero(y[:, 2] >= 0)
    ids = np.column_stack((pos, y[pos, 2].astype(int)))
    assert ids.shape == (480, 2) and np.all(y[ids, 5] > 0)
    truth = y[ids, 6:44]
    gap = truth[:, 1] - truth[:, 0]
    distinct = np.maximum.accumulate(
        (x[ids[:, 0]] != x[ids[:, 1]]).any(-1), axis=1
    )
    active = distinct & (abs(gap) > 1e-5)
    difficult = active & (truth[:, 1] > 0.10) & (truth[:, 1] <= 0.12)
    _, curves, _ = juntos(x[ids.ravel()])
    fields = curves[..., 0].reshape(480, 2, 4, 38)
    results = []
    for j in range(4):
        errors = fields[:, :, j] - truth
        results.append(
            dict(
                family=j,
                active=compare(errors, active),
                difficult=compare(errors, difficult),
                before=compare(errors, abs(gap) <= 1e-5),
            )
        )
    return dict(
        source=sha(Path(__file__)),
        scores=sha(HERE / "Estres.json"),
        input=digest,
        results=results,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--banco", type=Path, required=True)
    torch.set_num_threads(1)
    print(json.dumps(evaluate(ap.parse_args().banco), indent=2, allow_nan=False))
