"""Abrir cada cohorte una vez verificado el sello. Las películas se leen individualmente."""

import csv
import json

import numpy as np
from politica346 import predict as earlier
from tejido343 import realign

from banco348 import HERE, B
from lector352 import verify
from lineal350 import corpus
from perfil350 import augment
from perfiles349 import features
from politica351 import configuration, decision, eligible, integrate, prior, supported
from red350 import ensemble, infer


def original(tag, rows):
    if tag in ("regresion", "adicional", "desarrollo"):
        return [prior(r) for r in rows]
    before = []
    for r in rows:
        cached = json.loads((B / "base" / (r["key"] + ".json")).read_text())
        assert cached["sha"] == r["sha"]
        b = cached["base"]
        before.append(
            None if not b else {"t": b["t90"], "at": b["at"], "side": cached["side"]}
        )
    return before


def run(tag):
    import torch

    torch.set_num_threads(1)
    verify()
    fresh = tag in ("examen", "replica")
    rows, z = features(tag)
    cfg = configuration()
    predictions = ensemble(z)
    obs = integrate(z, predictions)
    old = original(tag, rows)
    choices = [decision(b, m, cfg) for b, m in zip(old, obs, strict=True)]
    # Ningún diagnóstico adicional interviene en la decisión de arriba.
    ref = earlier(z)
    if fresh:
        lin = corpus(tag)
        clocks = infer({"linear": lin}, "lineal")["t"].mean(0)
        _, profile = augment(z["shape"])
    out = []
    samples = {}
    for i, (r, m, (results, w, q)) in enumerate(zip(rows, obs, choices, strict=True)):
        valid = bool(m["valid"])
        row = {
            k: r[k]
            for k in (
                "key",
                "sha",
                "seed",
                "family",
                "case",
                "glove",
                "light",
                "crf",
                "contrast",
                "limit",
                "start",
                "T",
            )
        }
        row.update(
            bank=tag,
            slot=r.get("slot"),
            stratum=r["band"],
            valid=valid,
            weight=w,
            supported=supported(m),
            eligible=eligible(m),
        )
        for name in (
            "start",
            "snr",
            "support",
            "fraction",
            "amplitude",
            "clip",
            "noise",
            "tail",
            "spread",
            "conflict",
            "error",
            "disp",
            "score",
        ):
            row["obs_" + name] = m[name] if valid else None
        for name in ("directa", "forma", "pareada", "fisica", "t"):
            row["net_" + name] = m[name] if valid else None
        row.update(
            net_anterior=float(ref["t"][i]) if valid else None,
            net_lineal=float(clocks[i]) if valid and fresh else None,
            evidence=q if valid else None,
        )
        for name, v in results.items():
            for field in ("t", "side", "at"):
                row[name + "_" + field] = (v or {}).get(field)
        out.append(row)
        if fresh and valid:

            def seq(x):
                return np.round(np.asarray(x, dtype=float), 4).tolist()

            samples[r["key"]] = {
                "visible": seq(z["plain"][i, :, 14] * 25),
                "zona": seq(z["shape"][i, :, :13].T),
                "forma": seq(z["shape"][i, :, 14]),
                "verdad": seq(realign(r["latent"], m["start"] - r["start"])),
                "pred": seq(predictions["deficit"][i]),
                "perfil": seq(profile[i]),
            }
    verify()
    name = {
        "examen": "Examen",
        "replica": "Replica",
        "regresion": "Regresion",
        "adicional": "Adicional",
        "desarrollo": "Desarrollo",
    }[tag]
    with (HERE / (name + "352.csv")).open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(out)
    if samples:
        (HERE / (name + "Curvas352.json")).write_text(
            json.dumps(samples, allow_nan=False, separators=(",", ":")) + "\n"
        )
    print(tag, len(out), flush=True)


if __name__ == "__main__":
    for tag in ("examen", "replica", "regresion", "adicional", "desarrollo"):
        run(tag)
