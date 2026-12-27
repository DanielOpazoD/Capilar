"""Repetir las emisiones desde MP4 con el lector de un solo archivo."""

from pathlib import Path
import json
from lector82b import Lector82B
from banco82 import HOME

root = Path(__file__).resolve().parent
reader = Lector82B()
cases = json.loads((root / "Lecturas.json").read_text())
out = []
for r in cases:
    if r["adjusted"] or r["seed"] == 3710001:
        a = reader.analizar(HOME / "replica82" / "clips" / (r["key"] + ".mp4"))
        diff = 0
        for k in ("base", "event", "adjusted"):
            assert bool(r[k]) == bool(a[k])
            if r[k]:
                diff = max(diff, abs(r[k]["t90"] - a[k]["t90"]))
                if r["T"]:
                    assert (abs(a[k]["t90"] - r["T"]) < 0.5) == (
                        abs(r[k]["t90"] - r["T"]) < 0.5
                    )
        assert diff <= 1 / 30
        out.append(dict(key=r["key"], maxDifference=diff))
(root / "Relectura.json").write_text(json.dumps(out, indent=1) + "\n")
print(len(out), max(r["maxDifference"] for r in out))
