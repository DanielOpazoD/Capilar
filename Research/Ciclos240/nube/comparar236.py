"""Cuánto se movía el reloj anterior en las mismas seis intervenciones de verde."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
import torch

from estres import HERE, SEED, read, require, sha, perturbations, summarize

PREVIOUS = HERE.parents[1] / "Ciclos234"
sys.path.insert(0, str(PREVIOUS))
from inferir236 import infer


@torch.inference_mode()
def evaluate(path):
    torch.set_num_threads(1)
    prior = read(PREVIOUS / "nube/Estres.json")
    require(prior["seed"] == SEED and sha(path) == prior["input"], "Datos")
    weights = [sha(PREVIOUS / f"nube/pesos/{i}.npz") for i in range(8)]
    require(prior["weights"] == weights, "Pesos")
    with np.load(path, allow_pickle=False) as f:
        x, y = [torch.from_numpy(f["verifica_" + k]) for k in ("x", "label")]
    results = {}
    for name, w in perturbations(x, y):
        if not name.startswith("green") and name != "clean":
            continue
        print(name, file=sys.stderr, flush=True)
        z = infer(w)
        if name == "clean":
            clean = z
        rows = []
        for j in range(4):
            row = summarize(y.numpy(), z[:, j], clean[:, j], j, z[:, 0])
            if name == "clean":
                old = prior["tests"]["clean"][j]
                for key in ("mae", "brier", "over90", "hits", "events90"):
                    np.testing.assert_allclose(row[key], old[key], atol=1e-5)
            rows.append(
                {
                    k: row[k]
                    for k in (
                        "family",
                        "mae",
                        "brier",
                        "over90",
                        "hits",
                        "events90",
                        "lost",
                        "gained",
                        "added",
                        "removed",
                        "displacement",
                    )
                }
            )
        results[name] = rows
    return dict(
        script=sha(Path(__file__)),
        stress=sha(HERE / "estres.py"),
        weights=weights,
        inference=sha(PREVIOUS / "inferir236.py"),
        input=prior["input"],
        results=results,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--banco", required=True, type=Path)
    print(json.dumps(evaluate(p.parse_args().banco), indent=2, allow_nan=False))
