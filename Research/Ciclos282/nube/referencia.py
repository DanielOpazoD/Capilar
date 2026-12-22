"""Congela los conteos y máscaras de la referencia anterior de 143 para la comparación."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def evaluate(bank, root):
    sys.path.insert(0, str(root))
    from inferir276 import juntos
    path = root / "nube"
    old = read(path / "Estres.json")
    assert old["input"] == sha(bank)
    assert old["inference"] == sha(root / "inferir276.py")
    assert old["weights"] == [sha(path / f"pesos/{i}.npz") for i in range(8)]
    with np.load(bank, allow_pickle=False) as data:
        x, y = data["verifica_x"], data["verifica_label"]
    z, c, _ = juntos(x)
    event = y[:, 0] > 0
    known = y[:, 5:6] > 0
    tissue = y[:, 6:44]
    band = known & (tissue >= 0.02) & (tissue <= 0.20)
    previous = read(path / "Partes.json")["results"]
    baselines = []
    for j in (0, 1):
        pmf = z[:, j, :38]
        prob = pmf.sum(1)
        high = prob > 0.90
        t = pmf @ (0.375 + 0.25 * np.arange(38)) / prob
        hit = event & (abs(t - y[:, 1]) < 0.5)
        summary = old["scores"][j]["clock"]
        masks = dict(controls=high & ~event, events=high & event, correct=high & hit)
        assert all(summary[key] == v.sum() for key, v in masks.items())
        residual = c[:, j, :, 0] - tissue
        baselines.append(
            dict(
                family=j,
                masks={k: np.packbits(v).tobytes().hex() for k, v in masks.items()},
                clock=summary,
                active=previous[j]["active"],
                bandMAE=float(abs(residual[band]).mean()),
                bandBias=float(residual[band].mean()),
            )
        )
    return dict(input=old["input"], source=sha(Path(__file__)),
                weights=old["weights"][:4], reference=baselines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--banco", type=Path, required=True)
    ap.add_argument("--anterior", type=Path, required=True)
    args = ap.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(evaluate(args.banco, args.anterior), indent=2, allow_nan=False))
