"""Unir la referencia con las predicciones congeladas. El predictor ignora las etiquetas."""

import csv
import json

import numpy as np

from banco354 import HERE, B
from lector358 import verify
from medir355 import measurements, reference
from politica357 import config, decide
from preparar355 import read, ready


def run(tag):
    verify()
    fresh = tag in ("examen", "replica")
    rr, z = read(tag)
    info, curves = measurements(z, fresh)
    if fresh:
        for r in rr:
            ready(B / "base" / (r["key"] + ".json"))
    ref = reference(tag, rr)
    cfg = config()
    predictions = [decide(o, m, cfg) for o, m in zip(ref, info, strict=True)]
    rows = []
    traces = {}
    for i, (r, m, (readings, meta)) in enumerate(
        zip(rr, info, predictions, strict=True)
    ):
        d = {
            k: r.get(k)
            for k in (
                "key",
                "sha",
                "seed",
                "family",
                "band",
                "slot",
                "match",
                "light",
                "case",
                "contrast",
                "glove",
                "start",
                "crf",
                "T",
                "limit",
            )
        }
        d.update(bank=tag, valid=bool(m["valid"]), **meta)
        for k in [
            "t",
            "clock",
            "sigma",
            "support",
            "snr",
            "start",
            "late8",
            "low8",
            "high8",
            "rank",
            "coherence",
            "event",
            "advance",
            "referenceNoise",
            "residual",
            "minScore",
            "supportNew",
            "optical",
            "high",
            "low",
            "hidden",
            "control",
        ]:
            d["obs_" + k] = m.get(k) if m["valid"] else None
        for name, p in readings.items():
            for field in ("t", "at", "side"):
                d[name + "_" + field] = (p or {}).get(field)
        rows.append(d)
        if m["valid"] and fresh:

            def arr(v):
                return np.asarray(v, float).round(5).tolist()

            traces[r["key"]] = {
                "target": r["latent"],
                "pred": arr(curves[i]),
                "light": arr(z["ref"][i, :, :3] @ np.array([-1, 0.74, 0.26])),
                "observed": arr(z["plain"][i, :, 14] * 25),
            }
    verify()
    with (HERE / (tag.capitalize() + "358.csv")).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    if fresh:
        (HERE / (tag.capitalize() + "Curvas358.json")).write_text(
            json.dumps(traces, separators=(",", ":"), allow_nan=False) + "\n"
        )
    print(tag, len(rr), flush=True)


if __name__ == "__main__":
    for name in ("examen", "regresion", "adicional", "replica"):
        run(name)
