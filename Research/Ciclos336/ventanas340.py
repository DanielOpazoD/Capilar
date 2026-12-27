"""Leer una exportación temporal autorizada. No extrae un T90 ni cambia el perfil congelado."""

import argparse
import json
from pathlib import Path

import numpy as np

FIELDS = ("cameraDelta", "movieDelta", "meanAbsoluteLoss")


def validate(data):
    def count(x, a, b):
        return type(x) is int and a <= x <= b

    if (
        data.get("schema") != "capilar-calibration-340"
        or data.get("windowMS") != 250
        or not count(data.get("pairs"), 3, 1200)
    ):
        raise ValueError("Se requiere una calibración 340")
    v = data["bins"]
    if not isinstance(v, list) or not 0 < len(v) <= 160 * 13:
        raise ValueError("Serie ausente o excesiva")
    seen = set()
    counts = [0] * 13
    for row in v:
        b, z, n = (row[k] for k in ("block", "zone", "count"))
        if (
            not count(b, 0, 159)
            or not count(z, 1, 13)
            or not count(n, 3, data["pairs"])
            or (b, z) in seen
        ):
            raise ValueError("Grupo temporal inválido")
        seen.add((b, z))
        counts[z - 1] += n
        a = np.array([row[k] for k in FIELDS], float)
        if (
            a.shape != (3, 3)
            or not np.isfinite(a).all()
            or (abs(a[:2]) > 255).any()
            or (a[2] > 510).any()
            or (a[2] < 0).any()
            or (abs(a[0] - a[1]) > a[2] + 0.00151).any()
        ):
            raise ValueError("Pérdida de color incompatible")
    if max(counts) > data["pairs"]:
        raise ValueError("Demasiadas observaciones")
    return v


def summarize(data):
    rows = validate(data)

    def stats(g):
        weight = [r["count"] for r in g]
        direct, movie, loss = (np.array([r[k] for r in g]) for k in FIELDS)
        # Ganancia descriptiva del MOV. Cambios de presión y de iluminación se mezclan.
        denom = np.sum(direct**2 * np.array(weight)[:, None], 0)
        slope = np.sum(direct * movie * np.array(weight)[:, None], 0)
        return {
            "groups": len(g),
            "pairsByZone": sum(weight),
            "channelError": np.round(
                np.average(loss, axis=0, weights=weight), 4
            ).tolist(),
            "gain": [
                round(float(a / b), 4) if b > 1e-6 else None
                for a, b in zip(slope, denom, strict=True)
            ],
        }

    return {
        "all": stats(rows),
        "zones": {
            str(z): stats([r for r in rows if r["zone"] == z])
            for z in sorted({r["zone"] for r in rows})
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("calibration", type=Path)
    args = parser.parse_args()
    if args.calibration.stat().st_size > 2000000:
        parser.error("Archivo excesivo")
    print(
        json.dumps(
            summarize(json.loads(args.calibration.read_text())),
            indent=2,
            allow_nan=False,
        )
    )
