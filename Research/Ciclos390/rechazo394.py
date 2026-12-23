"""Desglosar el primer motivo de abstención. Conservar todas las causas solapadas."""

import csv
import json
from collections import Counter

from banco390 import read
from metricas394 import HERE


def main():
    by = {}
    with (HERE / "Evaluacion394.csv").open() as f:
        for r in csv.DictReader(f):
            by[r["key"]] = r
    assert len(by) == 960
    result = {}
    for profile in read():
        r = by[profile["key"]]
        assert r["sha"] == profile["sha"]
        if r["final_side"] or r["decision"] != "tejido sin respaldo":
            continue
        m, p = profile["m"], profile["p"]
        flags = {
            "coherencia": m["coherence"] < 0.35,
            "orden": m["rank"] < 0.5,
            "calidad": m["quality"] < 0.08,
            "sin_codec": p["codec"] is None,
            "perdida": p["loss"],
        }
        why = [k for k, v in flags.items() if v]
        assert why
        group = "control" if not r["T"] else "late" if float(r["T"]) >= 8 else "target"
        cell = result.setdefault(
            group,
            {
                "n": 0,
                "any": Counter(),
                "only": Counter(),
                "combinations": Counter(),
                "high_score": 0,
            },
        )
        cell["n"] += 1
        cell["any"].update(why)
        if len(why) == 1:
            cell["only"].update(why)
        cell["combinations"]["+".join(why)] += 1
        cell["high_score"] += int(float(r["conjunto_event"]) >= 0.92)
    for name, cell in result.items():
        assert sum(cell["combinations"].values()) == cell["n"]
        print(name, cell["n"], cell["any"], cell["only"], cell["high_score"])
    (HERE / "Rechazo394.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
