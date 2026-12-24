"""Diagnóstico posterior de los pares activo/detenido. No interviene en la lectura."""

import json
from rutas520 import HERE
import numpy as np


def run():
    rr = list(map(json.loads, (HERE / "Evaluacion520.jsonl").read_text().splitlines()))
    data = {(r["seed"], r["crf"], r["case"]): r for r in rr}
    assert len(data) == 432
    out = {}
    for crf in [None, 0, 18, 28]:
        sub = [a for a in rr if a["T"] and (crf is None or crf == a["crf"])]
        pairs = [(a, data[a["seed"], a["crf"], "detenida"]) for a in sub]
        usable = [(a, b) for a, b in pairs if a["valid"] and b["valid"]]
        out["total" if crf is None else str(crf)] = cur = dict(pairs=len(pairs), valid=len(usable))
        for arm in [0, 1, 2, 3, "geo", "seq"]:

            def score(r):
                if isinstance(arm, int):
                    return r["geo"]["arms"][arm]
                return [r[arm][k] for k in ["event", "arrived", "late", "point"]]

            near = [a for a, b in usable if 7 <= a["T"] <= 8.5]
            diff = np.array([score(a)[1] - score(b)[1] for a, b in usable])
            cur[str(arm)] = dict(
                wins=int((diff > 1e-6).sum()),
                ties=int((abs(diff) <= 1e-6).sum()),
                meanGap=float(diff.mean()),
                nNear=len(near),
                mae=float(np.mean([abs(score(a)[3] - a["T"]) for a in near])),
                sideAccuracy=float(
                    np.mean([(score(a)[2] >= 0.5) == (a["T"] >= 8) for a in near])
                ),
            )
        cur["decisions"] = {
            k: dict(
                coverage=sum(bool(a[k]) for a in sub),
                added=sum(bool(a[k]) and not a["496"] for a in sub),
            )
            for k in ["496", "514R", "520"]
        }
    (HERE / "Pares520.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
