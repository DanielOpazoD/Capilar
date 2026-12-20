"""Releer todos los casos con cifra y una abstención por grupo desde el archivo."""

import csv

from examen80 import save
from inferir80 import HERE, HOME
from lector80 import Lector80


def audit():
    reader = Lector80()
    tested = []
    blank = set()
    for r in csv.DictReader((HERE / "Comparacion.csv").open()):
        group = r["group"]
        if not (r["80_seconds"] or r["denso_seconds"]):
            if group in blank:
                continue
            blank.add(group)
        path = HOME / group / "clips" / (r["key"] + ".mp4")
        z = reader.analizar(path)
        diffs = {}
        for k, l in (("event", "80"), ("dense", "denso")):
            v = z[k]
            t = r[l + "_seconds"]
            assert bool(t) == bool(v), r["key"]
            if t:
                delta = abs(float(t) - v["t90"])
                assert delta <= 1 / 30 and abs(float(r[l + "_at"]) - v["at"]) <= 1 / 30
                diffs[k] = delta
        tested.append(dict(key=r["key"], differences=diffs))
    save("Relectura.json", tested)
    print(
        len(tested),
        max([d for r in tested for d in r["differences"].values()], default=0),
    )


if __name__ == "__main__":
    audit()
