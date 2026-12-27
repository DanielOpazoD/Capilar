"""Análisis exploratorio por identidad, tras comprobar el número de controles altos."""

import argparse, json
from pathlib import Path
import numpy as np
import torch
from estres import forecast
from comprobar import HERE, read, sha


def delta(a, b):
    return dict(
        shared=int((a & b).sum()),
        added=int((~a & b).sum()),
        removed=int((a & ~b).sum()),
    )


def compare(bank):
    stats = read(HERE / "Estres.json")
    assert sha(bank) == stats["input"]
    with np.load(bank, allow_pickle=False) as data:
        z = forecast(data["verifica_x"])
        y = data["verifica_label"]
    moving = np.array(read(HERE / "Manos.json")["factorial"])[:, 4:].ravel()
    high = z[:, :, 1] > 0.90
    controls = (y[:, 0] == 0)[:, None]
    accurate = (~controls) & (abs(z[:, :, 0] - y[:, 1:2]) < 0.5)
    positive = high & ~controls
    negative = high & controls
    good = high & accurate
    result = []
    for i in range(4):
        raw = stats["families"][i]["raw"]
        assert (
            negative[:, i].sum() == raw["controlsHigh"]
            and good[:, i].sum() == raw["hitsHigh"]
        )
        result.append(
            dict(
                family=i,
                events=delta(positive[:, 0], positive[:, i]),
                controls=delta(negative[:, 0], negative[:, i]),
                correct=delta(good[:, 0], good[:, i]),
                movingControls=delta(negative[moving, 0], negative[moving, i]),
                movingCorrect=delta(good[moving, 0], good[moving, i]),
            )
        )
    return dict(
        stress=sha(HERE / "Estres.json"), source=sha(Path(__file__)), results=result
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--banco", type=Path, required=True)
    torch.set_num_threads(1)
    print(json.dumps(compare(ap.parse_args().banco), indent=2, allow_nan=False))
