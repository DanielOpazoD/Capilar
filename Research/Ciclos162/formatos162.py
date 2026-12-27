"""Comprobar el factor CRF real. El nombre histórico crf27 se usa como alias de la copia original."""

from pathlib import Path
import json, re, hashlib
from collections import Counter

ROOT = Path(__file__).resolve().parent


def run():
    out = {}
    for run, folder in ((156, "Ciclos156"), (162, "Ciclos162")):
        base = ROOT.parents[1] / f"build/ciclos{run}" / "estres/reto"
        data = json.loads((ROOT.parent / folder / f"r{run}/Codec.json").read_text())
        records = []
        for p in data:
            rows = json.loads((base / (str(p["seed"]) + ".json")).read_text())
            for j, key in enumerate(p["keys"]):
                raw = (base / "clips" / (key + ".mp4")).read_bytes()
                assert (
                    hashlib.sha256(raw).hexdigest()
                    == p["variants"]["crf27"]["details"][j]["sha"]
                )
                point = rows[p["slot"] + j]
                assert point["key"] == key
                m = re.search(rb"\bcrf=(\d+\.\d+)\b", raw)
                assert m and float(m[1]) == point["crf"]
                records.append(dict(key=key, seed=p["seed"], crf=point["crf"]))
        assert len(records) == 192 and len({r["key"] for r in records}) == 192
        hist = Counter(r["crf"] for r in records)
        print(run, hist)
        out[run] = dict(counts=hist, clips=records)
    (ROOT / "r162/Codificacion.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    run()
