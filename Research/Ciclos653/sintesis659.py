"""Agrupar exposiciones de igual diseño sin tratarlas como familias independientes."""

import csv

from banco653 import CAMERAS, WORK


def rows(file):
    with file.open() as s:
        return list(csv.DictReader(s))


def write(file, table):
    with file.open("w", newline="") as out:
        w = csv.DictWriter(out, fieldnames=list(table[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(table)


def group(data, columns, expected):
    groups = {}
    for r in data:
        groups.setdefault(tuple(r[k] for k in columns), []).append(r)
    for key, vals in groups.items():
        if len(vals) != expected:
            raise ValueError("Serie incompleta")
        yield dict(zip(columns, key, strict=True)), vals


def mean(values, metric, weight):
    den = sum(int(v[weight]) for v in values)
    if den:
        return sum(int(v[weight]) * float(v[metric] or 0.0) for v in values) / den
    return None


def main(work=WORK):
    times = []
    data = [v for v in rows(work / "Balance659.csv") if v["ensayo"] == "conjunto"]
    for k, v in group(data, ["origen", "tramo", "lector"], 3):
        if {x["exposicion"] for x in v} != set(CAMERAS):
            raise ValueError("Se repite una exposición")
        for field in (
            "llegadas",
            "cifras",
            "aciertos",
            "nuevas",
            "aciertos_nuevas",
            "retiradas",
            "a_acierto",
            "a_error",
            "comunes",
            "controles",
            "fp",
            "fp_nuevos",
            "pendientes",
            "anticipaciones",
            "anticipaciones_nuevas",
        ):
            k[field] = sum(int(x[field]) for x in v) if v[0][field] else None
        k["cobertura_pct"] = 100 * k["cifras"] / k["llegadas"]
        k["mae_s"] = mean(v, "mae_s", "cifras")
        k["mae_comunes_s"] = mean(v, "mae_comunes_s", "comunes")
        times.append(k)
    write(work / "Totales659.csv", times)
    light = []
    data = [r for stage in (658, 659) for r in rows(work / f"Optica{stage}.csv")]
    for k, v in group(data, ["caso", "ventanaS", "metodo"], 6):
        if len({(x["etapa"], x["camara"]) for x in v}) != 6:
            raise ValueError("Se repite una réplica o exposición")
        k["tomas"] = sum(int(x["tomas"]) for x in v)
        for field in ("maeSitio", "maeMedia", "maeEspacial"):
            k[field] = mean(v, field, "tomas")
        light.append(k)
    write(work / "Color659.csv", light)


if __name__ == "__main__":
    main()
