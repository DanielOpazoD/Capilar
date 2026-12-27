"""Resumen descriptivo por pareja y por calidad de las reconstrucciones."""
from pathlib import Path
from statistics import median
import json

data = json.loads(Path(__file__).with_name("Comparacion.json").read_text())
for label in ("raw", "original", "crf18", "crf12", "crf0", "rgb0"):
    rows = [r["raw"] if label == "raw" else r["encoded"][label] for r in data]
    print(
        label,
        "primer píxel y primera región",
        *[round(median(r[k] for r in rows), 4) for k in ("firstPixel", "firstZone")],
        "pares con píxeles y regiones distintos antes de 0,5 s",
        *[sum(r[k] < 0.5 for r in rows) for k in ("firstPixel", "firstZone")],
        "tamaño relativo",
        "-" if label == "raw" else round(median(
            v["bytes"] / r["encoded"]["original"]["bytes"]
            for v, r in zip(rows, data, strict=True)
        ), 3),
    )
    for period in ("early", "late"):
        print(period, {
            k: round(median(r[period][k] for r in rows), 6)
            for k in rows[0][period]
        })
