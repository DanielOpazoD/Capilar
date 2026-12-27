"""Balance de exposiciones y familias del segundo experimento, con controles por identidad."""

import csv
import json
from pathlib import Path

import numpy as np

from banco644 import CAMERAS, WORK
from evaluar649 import BASE


def _table(work, cycle, mode):
    with (work / f"Predicciones{cycle}.csv").open() as f:
        records = list(csv.DictReader(f))
    cells = [[x for x in records if x["condicion"] == c] for c in CAMERAS]

    def key(x):
        return x["replica"], x["grupo"], x["id"], x["caso"], x["T90"], x["origen"]

    if any(list(map(key, c)) != list(map(key, cells[0])) for c in cells[1:]):
        raise ValueError("Las exposiciones no corresponden a la misma familia")
    labels = cells[0]
    data = dict(
        group=np.array([int(x["grupo"]) for x in labels]),
        source=np.array([x["origen"] for x in labels]),
        case=np.array([x["caso"] for x in labels]),
        t=np.array([float(x["T90"] or "nan") for x in labels]),
    )
    if len(labels) != 8 * len(np.unique(data["group"])) or len(
        {r["id"] for r in labels}
    ) != len(labels):
        raise ValueError("Faltan variantes o se duplicaron observaciones")
    for k, m in [("b", BASE), ("y", mode)]:
        data[k] = np.array([[float(x[m] or "nan") for x in c] for c in cells]).T
    return data


def summarize(table, source):
    keep = (
        (table["source"] == source)
        if source != "total"
        else np.ones(len(table["group"]), bool)
    )
    t = table["t"][keep, None]
    a, b = [table[k][keep] for k in ("b", "y")]
    arrivals = np.isfinite(t[:, 0])
    if np.unique(table["group"][keep]).size != arrivals.sum():
        raise ValueError("Se necesita una sola llegada por familia")
    yes = arrivals[:, None]
    pending = table["case"][keep, None] == "pendiente"
    negative = ~(pending | yes)
    old, new = np.isfinite(a), np.isfinite(b)
    first, second = old.any(1), new.any(1)
    common = old & new & yes
    err0, err1 = abs(a - t), abs(b - t)
    ok0, ok1 = (err0 < 0.5), (err1 < 0.5)

    def mean(x):
        return float(np.mean(x)) if x.size else None

    row = {
        "familias": int(arrivals.sum()),
        "exposiciones_con_cruce": int(arrivals.sum() * len(CAMERAS)),
        "familias_antes": int((first & arrivals).sum()),
        "familias_despues": int((second & arrivals).sum()),
        "familias_primera_cifra": int((arrivals & second & ~first).sum()),
        "familias_ultima_perdida": int((arrivals & first & ~second).sum()),
        "altas": int((yes & new & ~old).sum()),
        "bajas": int((yes & old & ~new).sum()),
        "altas_acertadas": int((yes & ok1 & ~old).sum()),
        "cambios_a_acierto": int((common & ok1 & ~ok0).sum()),
        "cambios_a_error": int((common & ok0 & ~ok1).sum()),
        "controles": int(negative.sum() * len(CAMERAS)),
        "fp_nuevos": int((negative & new & ~old).sum()),
        "pendientes": int(pending.sum() * len(CAMERAS)),
        "anticipaciones_nuevas": int((pending & new & ~old).sum()),
        "comunes": int(common.sum()),
    }
    for suffix, emit, hit, err in [
        ("antes", old, ok0, err0),
        ("despues", new, ok1, err1),
    ]:
        row.update(
            {
                k + "_" + suffix: v
                for k, v in {
                    "cifras": int((yes & emit).sum()),
                    "cobertura_pct": float(100 * emit[arrivals].mean()),
                    "aciertos": int(hit.sum()),
                    "aciertos_tres_camaras": int(hit.all(1).sum()),
                    "mae_s": mean(err[yes & emit]),
                    "mae_comun_s": mean(err[common]),
                    "fp": int((negative & emit).sum()),
                    "anticipaciones": int((pending & emit).sum()),
                }.items()
            }
        )
    return row


def run(work=WORK):
    work = Path(work)
    adoption = json.loads((work / "Adopcion652.json").read_text())
    winner = adoption["lector"]
    candidates = list(dict.fromkeys([winner, *adoption["orden651"]]))
    lines = []
    for m in candidates:
        tables = [_table(work, c, m) for c in [651, 652]]
        if np.intersect1d(*[v["group"] for v in tables]).size:
            raise ValueError("Una familia se repite en la confirmación")
        both = {k: np.concatenate([d[k] for d in tables]) for k in tables[0]}
        for stage, table in zip(("651", "652", "ambas"), [*tables, both], strict=True):
            for name in ("general", "total", "otrasLuces", "copias"):
                r = summarize(table, name)
                if m == winner and (r["fp_nuevos"] or r["anticipaciones_nuevas"]):
                    raise ValueError("Una falsa medición nueva invalida la promoción")
                lines.append(
                    dict(etapa=stage, origen=name, lector=m, adoptado=m == winner, **r)
                )
    with (work / "Familias652.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lines[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(lines)


if __name__ == "__main__":
    run()
