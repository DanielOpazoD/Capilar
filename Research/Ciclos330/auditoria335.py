"""Comparación de la réplica por película y motivos de abstención en cada formato."""

import csv
import json
import math
from collections import Counter, defaultdict

from informe335 import challenge, compare, row_stats
from respaldo334 import PARAM, ROOT, apply, rows


def audit():
    cfg = json.loads(PARAM.read_text())
    by = defaultdict(list)
    original = list(rows("TomasReplica.csv"))
    assert len(original) == 384
    entries = []
    for r in original:
        b = apply(r, cfg)
        by[r["format"]].append(b)
        valid = row_stats(b, "334")
        rec = {
            "mano": r["seed"],
            "formato": r["format"],
            "condicion": r["arm"],
            "guante": r["glove"],
            "archivo": r["key"],
            "referencia_s": r["T"],
            "control_sin_cruce": int(r["T"] is None),
            "via": b["route"],
            "salida_334R": {
                None: "Sin lectura",
                0: "Lado incierto",
                1: "≥8 s",
                -1: "<8 s",
            }[b["side"]],
        }
        for k, w in (("244", r), ("334", r), ("334R", b)):
            tag = "334" if k == "334R" else k
            err, fp = compare(w, tag)
            rec["tiempo_interno_" + k] = (w[tag] or {}).get("t90")
            rec["error_absoluto_" + k] = float(err) if math.isfinite(err) else None
            rec["falsa_alarma_" + k] = int(fp)
        rec["acierto_conjunto_334R"] = int(valid[6])
        entries.append(rec)
    with (ROOT / "Comparacion334R.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, list(entries[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(entries)
    out = {}
    for fmt, d in by.items():
        missed = [r for r in d if r["T"] and not r["334"]]
        out[fmt] = {
            "missed": Counter(r["route"] for r in missed),
            "missedLate": Counter(r["route"] for r in missed if r["T"] >= 8),
            "extra": Counter(r["arm"] for r in d if r["route"] == "adicional"),
        }
    old = [apply(r, cfg) for r in rows("Tomas335.csv") if r["serie"] == "reto"]
    out["challengeExploratory334R"] = challenge(old)["334"]
    (ROOT / "Auditoria335.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    print(out)


if __name__ == "__main__":
    audit()
