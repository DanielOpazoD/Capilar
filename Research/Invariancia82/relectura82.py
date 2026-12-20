"""Comprobar que una medición individual reproduce la lectura por lotes."""

import json
from banco82 import HERE, HOME
from lector82 import Lector82


def check():
    reader = Lector82()
    selected = []
    seen = set()
    for name in ["Lecturas", "Reto"]:
        for r in json.loads((HERE / (name + ".json")).read_text()):
            key = (r["arm"], r["slot"])
            if r["event"] or r["base"] or key not in seen:
                selected.append(r)
                seen.add(key)
    audit = []
    for r in selected:
        result = reader.analizar(HOME / r["arm"] / "clips" / (r["key"] + ".mp4"))
        gap = 0.0
        for k in ["base", "event"]:
            assert bool(r[k]) == bool(result[k]), r["key"]
            if result[k]:
                gap = max(
                    gap,
                    max(abs(result[k][j] - r[k][j]) for j in ["onset", "at", "t90"]),
                )
        assert gap <= 1.0 / 30
        audit.append(dict(key=r["key"], maxDifference=gap))
    (HERE / "Relectura.json").write_text(json.dumps(audit, indent=1) + "\n")
    print(len(audit), max(a["maxDifference"] for a in audit))


if __name__ == "__main__":
    check()
