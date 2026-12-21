"""Comprobar el parámetro CRF en las cabeceras x264 originales sin abrir resultados."""

from collections import Counter
from pathlib import Path
import json
import re


HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2] / "build/ciclos168"


def audit(bank):
    counts = Counter()
    per_hand = {}
    arms = ("prueba", "testigo") if bank == "173" else ("reto",)
    folder = BASE / bank
    stamp = json.loads((folder / "ready.json").read_text())
    for arm in arms:
        rows = json.loads((folder / (arm + ".json")).read_text())
        for row in rows:
            path = folder / arm / "clips" / (row["key"] + ".mp4")
            with path.open("rb") as stream:
                crf = re.search(rb"crf=([0-9.]+)", stream.read(65536))
            assert crf and float(crf.group(1)) == row["crf"]
            counts[row["crf"]] += 1
            assert per_hand.setdefault(row["seed"], row["crf"]) == row["crf"]
    assert sum(counts.values()) == stamp["videos"]
    assert len(per_hand) == stamp["hands"]
    return dict(videosPerCRF=counts, handsPerCRF=Counter(per_hand.values()))


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Ejecutar sin -O")
    result = {bank: audit(bank) for bank in ("173", "deriva", "estres")}
    (HERE / "CompresionOriginal.json").write_text(json.dumps(result, sort_keys=True, indent=1) + "\n")
