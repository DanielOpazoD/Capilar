import csv
import json
import shutil

from inferir80 import HERE, HOME
from red80 import GRID

rows = list(csv.DictReader(open("Comparacion.csv")))
res = json.load(open("Resultados.json"))
data = dict(
    camera=[
        [n, res[k]["80"]]
        for k, n in [
            ("cameraBase", "Original"),
            ("codec", "Recodificación"),
            ("normal", "Luz normal"),
            ("estres", "Estrés"),
        ]
    ],
    xy=GRID.round(3).astype(float).tolist(),
    test=res["ablation"],
    pairs=res["pairs"],
    rows=[],
)
lookup = {}


def value(x):
    return float(x) if x else None


for r in rows:
    lookup[r["key"]] = r
    if r["paired"]:
        continue
    data["rows"].append(
        [r["group"], value(r["T"])]
        + [
            [value(r[l + "_error"]), r[l + "_fp"] == "True"]
            for l in ("79", "denso", "80")
        ]
    )


def pr(r):
    a = lookup[r["paired"]]
    x, y = value(a["80_seconds"]), value(r["80_seconds"])
    return (
        bool(x) != bool(y),
        x and y and abs(x - y) or 0,
        float(r["T"]) >= 6,
        bool(x or y),
    )


r = max((r for r in rows if r["paired"] and not r["arm"]), key=pr)
no, yes = sorted([r, lookup[r["paired"]]], key=lambda s: s["mode"] == "rebote")
data.update(t=value(r["T"]), start=value(r["start"]))
for f, v in [("SinRebote", no), ("ConRebote", yes)]:
    shutil.copyfile(
        HOME / v["group"] / "clips" / (v["key"] + ".mp4"), HERE / (f + ".mp4")
    )


def show(v):
    return (
        ("T90 de %.2f s" % value(v["80_seconds"])).replace(".", ",")
        if v["80_seconds"]
        else "Sin cifra"
    )


def label(v):
    return str(round(v, 2)).replace(".", ",")


message = (
    "Se cumplieron los criterios técnicos en la simulación. Falta validación con grabaciones reales."
    if res["pass"]
    else "Capilar 80 no cumplió todos los criterios de mejora. La app instalada continúa sin cambios."
)
descr = (
    "El cambio de color posterior al cruce hace que el lector entregue una cifra en una sola de las versiones."
    if pr(r)[0]
    else "Compara las dos lecturas con el tiempo de referencia del simulador. El video comienza a reproducirse desde la retirada al llevar la barra al inicio."
)
s = (HERE / "panel" / "plantilla.html").read_text()
for k, v in [
    ("T", label(data["t"])),
    ("NO", show(no)),
    ("YES", show(yes)),
    ("DECISION", message),
    ("EXAMPLE", descr),
    ("DATA", json.dumps(data, separators=(",", ":"))),
]:
    s = s.replace("__" + k + "__", v)
open("Panel.html", "w").write(s)
print(no["key"], yes["key"], data["t"], show(no), show(yes))
