"""Visor local de 57 cuadros del simulador con coordenadas de referencia."""

import base64, json
from pathlib import Path
import numpy as np
import cv2
from mapas462 import WORK, LOCAL
from rastreo459 import K

HERE = Path(__file__).resolve().parent


def sample(row):
    with (
        np.load(WORK / f"verdad/{row['seed']}.npz") as truth,
        np.load(LOCAL / (row["key"] + ".npz")) as z,
    ):
        assert row["sha"] == truth["sha"].item() == z["sha"].item()
        assert np.array_equal(z["frames"][..., 2], truth["frames"])
        target = truth["trajectory"][:, K]
        frames = []
        for i, frame in enumerate(z["frames"]):
            pixels = cv2.imencode(".png", frame)[1]
            frames.append(
                dict(
                    image=base64.b64encode(pixels).decode("ascii"),
                    time=float(z["times"][i]),
                    actual=target[i].tolist(),
                    prior=truth["centers"][i].tolist(),
                    current=z["centers"][i].tolist() if z["valid"][i] else None,
                )
            )
        return frames


if __name__ == "__main__":
    rows = list(
        map(json.loads, (HERE / "Evaluacion466.jsonl").read_text().splitlines())
    )
    selected = [31024017, 31025017, 31025019]
    examples = [
        sample(next(r for r in rows if r["seed"] == seed and r["T"] and r["crf"] == 0))
        for seed in selected
    ]
    (HERE / "Centro466.html").write_text(
        (HERE / "visor466.template")
        .read_text()
        .replace("/*CAPTURE*/", json.dumps(examples, allow_nan=False))
    )
