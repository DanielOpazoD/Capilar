"""Preparar series exclusivamente sintéticas para el visor local."""

import json

import numpy as np

from conjunto344 import arrays, blinded, records
from lector346 import coef, verify
from politica346 import predict
from tejido343 import HERE, realign


def main():
    verify()
    rr = records("examen")
    z = arrays(blinded(rr), coef())
    p = predict(z)
    samples = {}

    def vector(a):
        return np.round(np.asarray(a, dtype=float), 3).tolist()

    for i, r in enumerate(rr):
        if not z["valid"][i]:
            continue
        dt = z["start"][i] - r["start"]
        samples[r["key"]] = {
            "visible": vector(z["gr0"][i]),
            "residual": vector(z["gr"][i]),
            "reference": vector(z["gain"][i, :, 1] - z["gain"][i, :, 0]),
            "predicted": vector(100 * (1 - p["latent"][i])),
            "target": vector(100 * (1 - realign(r["latent"], dt))),
            "offset": round(float(dt), 4),
        }
    (HERE / "Curvas346.json").write_text(
        json.dumps(samples, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
