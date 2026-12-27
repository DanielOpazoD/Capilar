"""Análisis exploratorio del desplazamiento de la fecha al mezclar semillas."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from estres import HERE, forecast, read, require, sha
from inferir252 import base, detalle


def separate(revised, original):
    """Devolver por separado la masa de cruce corregida y el reloj condicional inicial."""
    p, _ = forecast(revised)
    _, t = forecast(original)
    return p, t


def audit(y, refined, primary):
    p, t = forecast(refined)
    p0, t0 = forecast(primary)
    corrected, fixed = separate(refined, primary)
    np.testing.assert_allclose(p, corrected)
    np.testing.assert_allclose(t0, fixed)
    event = y[:, 0] > 0
    shift = abs(t - t0)
    groups = {}
    for name, idx in [
        ("all", np.ones(len(p), dtype=bool)),
        ("events", event),
        ("eventsHigh", event & (p > 0.9)),
        ("bothHigh", event & (p > 0.9) & (p0 > 0.9)),
    ]:
        require(idx.any(), "Subgrupo vacío")
        groups[name] = dict(
            n=int(idx.sum()),
            mean=float(shift[idx].mean()),
            p95=float(np.quantile(shift[idx], 0.95)),
            maximum=float(shift[idx].max()),
            moved=int((shift[idx] >= 0.5).sum()),
        )
    for name, u in [("revised", t), ("fixed", fixed)]:
        errors = abs(u - y[:, 1])
        groups[name] = dict(
            hits=int((event & (errors < 0.5)).sum()),
            hitsHigh=int((event & (errors < 0.5) & (p > 0.90)).sum()),
            mae=float(errors[event].mean()),
        )
    return groups


@torch.inference_mode()
def evaluate(path):
    torch.set_num_threads(1)
    src = read(HERE / "Estres.json")
    require(sha(path) == src["input"], "Banco")
    require(src["weights"] == [sha(HERE / f"pesos/{i}.npz") for i in range(8)], "Pesos")
    with np.load(path, allow_pickle=False) as f:
        x = f["verifica_x"]
        revised, original = detalle(x), base(x)
        y = f["verifica_label"]
    rows = [audit(y, revised[:, j], original[:, j]) for j in range(4)]
    for row, d in zip(rows, src["tests"]["clean"]):
        require(
            row["revised"]["hits"] == d["hits"]
            and row["fixed"]["hits"] == d["foundation"]["hits"],
            "Aciertos",
        )
    return dict(
        stress=sha(HERE / "Estres.json"), source=sha(Path(__file__)), results=rows
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--banco", type=Path, required=True)
    print(json.dumps(evaluate(p.parse_args().banco), indent=2, allow_nan=False))
