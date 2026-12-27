"""Una fila por película, con tiempos y errores de las tres variantes."""

import json, csv
from pathlib import Path

root = Path(__file__).resolve().parent
with (root / "Comparacion.csv").open("w") as f:
    for i, r in enumerate(json.loads((root / "Lecturas.json").read_text())):
        line = {
            k: r[k]
            for k in ("key", "seed", "camera", "glove", "mode", "slot", "start", "T")
        }
        for name, k in [("81", "base"), ("82", "event"), ("82B", "adjusted")]:
            e = r[k]
            valid = bool(e and r["T"] and e["at"] + 1e-7 >= r["start"] + r["T"])
            error = abs(e["t90"] - r["T"]) if valid else None
            line.update(
                {
                    name + "_t90": e and e["t90"],
                    name + "_error": error,
                    name + "_hit": valid and error < 0.5,
                    name + "_fp": bool(e and not valid),
                }
            )
        if i == 0:
            w = csv.DictWriter(f, fieldnames=list(line), lineterminator="\n")
            w.writeheader()
        w.writerow(line)
