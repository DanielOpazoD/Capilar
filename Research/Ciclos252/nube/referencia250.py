"""Evaluar únicamente las dos semillas de contraste tenue de 250 en el mismo banco de selección."""

import argparse
from pathlib import Path
import sys
import json

import numpy as np
import torch

from estres import (
    HERE,
    read,
    require,
    sha,
    perturbations,
    forecast,
    subset,
    boundary,
    SEED,
)

PREVIOUS = HERE.parents[1] / "Ciclos246"
sys.path.insert(0, str(PREVIOUS))
from inferir250 import network


@torch.inference_mode()
def evaluate(bank, dest):
    torch.set_num_threads(1)
    old = read(HERE / "Estres250.json")
    require(sha(bank) == old["input"] and old["seed"] == SEED, "Banco")
    require(sha(PREVIOUS / "inferir250.py") == old["inference"], "Inferencia")
    weights = [sha(PREVIOUS / "nube/pesos" / f"{i}.npz") for i in (2, 3)]
    require(weights == old["weights"][2:4], "Pesos anteriores")
    with np.load(bank, allow_pickle=False) as f:
        x, y = [torch.from_numpy(f["verifica_" + key]) for key in ("x", "label")]
    records = {}
    arrays = {}
    labels = y.numpy()
    events = labels[:, 0] > 0
    for tag, w in perturbations(x, y):
        print(tag, file=sys.stderr, flush=True)
        predictions = []
        for i in (2, 3):
            raw = []
            for d in w.split(80):
                logits, _, _, _, near, _ = network(i)(d, aux=True, optical=True)
                raw.append(torch.cat([logits.softmax(1), near.sigmoid()[:, None]], 1))
            predictions.append(torch.cat(raw).numpy().astype(float))
        combined = np.mean(predictions, axis=0)
        p, t = forecast(combined)
        halt = combined[:, -1]
        z = dict(
            hits=int((events & (abs(t - labels[:, 1]) < 0.5)).sum()),
            over90=int(((~events) & (p > 0.90)).sum()),
            mae=float(abs(t[events] - labels[events, 1]).mean()),
            slow=subset(labels, p, t, halt),
            boundary=boundary(labels, p, t, halt),
        )
        if tag in old["tests"]:
            for k in ("hits", "over90", "mae"):
                np.testing.assert_allclose(z[k], old["tests"][tag][1][k], atol=1e-5)
        records[tag] = z
        arrays[tag] = np.stack([p, t, halt], 1)
    np.savez_compressed(dest, **arrays)
    return dict(
        input=sha(bank),
        matrix=sha(dest),
        weights=weights,
        script=sha(Path(__file__)),
        stress=sha(HERE / "estres.py"),
        tests=records,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--banco", type=Path, required=True)
    p.add_argument("--destino", type=Path, required=True)
    args = p.parse_args()
    print(json.dumps(evaluate(args.banco, args.destino), indent=2, allow_nan=False))
