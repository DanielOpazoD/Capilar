"""Exploratory intervals for the ablation, clustered by hand."""

import json, csv
from rasgos77 import HERE
from evaluar75 import interval

rows = []
for r in csv.DictReader((HERE / "Comparacion.csv").open()):

    def read(k):
        return dict(
            valid=r[k + "_valid"] == "True",
            hit=r[k + "_hit"] == "True",
            error=float(r[k + "_error"] or 0),
        )

    rows.append(
        {
            "group": r["group"],
            "seed": r["seed"],
            "T": float(r["T"]) if r["T"] else None,
            "74B": read("76"),
            "75": read("SoloAdmision"),
        }
    )
(HERE / "IntervaloConservador.json").write_text(json.dumps(interval(rows), indent=1))
