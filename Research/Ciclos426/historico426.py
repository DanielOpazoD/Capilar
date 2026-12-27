"""Añadir únicamente 424 al desarrollo en el formato ya usado por 420."""

import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ZZ = HERE.parents[1] / "build/ciclos426"
Z = ZZ.parent / "ciclos420"


def add():
    import banco424
    import torch
    from datos402 import expand, observations
    from inferir414 import predict
    from informacion405 import context
    from metricas424 import REFS

    torch.set_num_threads(1)
    blocks = []
    for tag in banco424.GROUPS:
        z = banco424.profiles(tag)
        blocks.append(expand(observations(z, banco424.inputs(tag)), z))
    x = np.concatenate(blocks)
    np.save(ZZ / "screen.npy", np.concatenate([np.load(Z / "screen.npy"), x]))
    with (
        (ZZ / "extra424.jsonl").open("w") as stream,
        (HERE.parent / "Ciclos420/Evaluacion424.csv").open() as f,
    ):
        for r, s, q, p in zip(
            csv.DictReader(f), banco424.read(), context(x), predict(x), strict=True
        ):
            assert r["sha"] == s["sha"] and r["key"] == s["key"]
            out = {}
            for k in REFS:
                out[k if k != "prev418" else "final"] = (
                    None
                    if not r[k + "_side"]
                    else {
                        "side": int(r[k + "_side"]),
                        "at": float(r[k + "_at"]),
                        "t": float(r[k + "_t"]) if r[k + "_t"] else None,
                    }
                )
            a = {
                k[9:]: float(v) for k, v in r.items() if k.startswith("conjunto_") and v
            }
            row = [
                s["T"],
                s["m"],
                s["start"],
                s["seed"],
                out,
                p["conjunto"],
                q,
                float(r["rival"]),
                float(r["loss417"]),
                {"conjunto": a},
                float(r["shared423"]),
            ]
            stream.write(json.dumps(row, allow_nan=False) + "\n")


if __name__ == "__main__":
    add()
