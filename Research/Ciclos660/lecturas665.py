"""Desglose descriptivo por lector ya evaluado, incluidos los descartados."""

import csv
from pathlib import Path

import numpy as np

from banco660 import WORK
from decision663 import MODES

BASE = MODES[0]


def compare(records, name):
    reached = np.asarray([r["caso"] == "llega" for r in records])
    pending = np.asarray([r["caso"] == "pendiente" for r in records])
    control = ~reached & ~pending
    y, baseline, value = [
        np.asarray([float(r[k] or "nan") for r in records]) for k in ("T90", BASE, name)
    ]
    if not np.array_equal(reached, np.isfinite(y)):
        raise ValueError("Se esperaba T90 de referencia solo en las llegadas")
    before, after = np.isfinite(baseline), np.isfinite(value)
    if not np.all((value[after] > 0) & (value[after] <= 8)):
        raise ValueError("Tiempo fuera de la ventana")
    error, old_error = abs(y - value), abs(y - baseline)
    common = reached & before & after
    good, previous = error < 0.5, old_error < 0.5
    summary = {
        "llegadas": reached,
        "conCifra": reached & after,
        "aciertos": good,
        "nuevas": reached & after & ~before,
        "aciertosNuevas": good & ~before,
        "retiradas": reached & ~after & before,
        "aciertosRetirados": previous & ~after,
        "mejoran": common & good & ~previous,
        "empeoran": common & ~good & previous,
        "controles": control,
        "fp": control & after,
        "fpNuevos": control & after & ~before,
        "fpEvitados": control & before & ~after,
        "pendientes": pending,
        "anticipaciones": pending & after,
        "anticipacionesNuevas": pending & after & ~before,
        "anticipacionesEvitadas": pending & before & ~after,
    }
    return {
        "lector": name,
        **{key: int(mask.sum()) for key, mask in summary.items()},
        "cambioAciertos": int(good.sum() - previous.sum()),
        "mae_s": float(error[reached & after].mean())
        if (reached & after).any()
        else None,
        "cambioMaeComun_s": float((error - old_error)[common].mean())
        if common.any()
        else None,
    }


def main(work=WORK):
    rows = []
    for stage in ("664", "665", "Swift664"):
        with (Path(work) / f"Predicciones{stage}.csv").open() as stream:
            reader = csv.DictReader(stream)
            names = [n for n in MODES if n in reader.fieldnames]
            records = list(reader)
        groups = {"total": records}
        if stage != "Swift664":
            groups["general"] = [r for r in records if r["origen"] == "general"]
        for label, group in groups.items():
            for name in names:
                rows.append({"ensayo": stage, "origen": label, **compare(group, name)})
    with (Path(work) / "Lecturas665.csv").open("w", newline="") as dest:
        out = csv.DictWriter(dest, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


if __name__ == "__main__":
    main()
