"""Auditar el coste de las reglas sobre series de desarrollo ya abiertas."""

import json

import numpy as np
from decision626 import MODES
from decision626 import read as decision
from evaluar618 import measures

from ajustar625 import CHECK, FIT, read
from referencia625 import HERE


def run():
    data = {}
    for k in FIT + CHECK:
        a, f, y, rows = read(k)
        b = a["b"]
        data[k] = {}
        for mode in ("621", *MODES):
            d = b if mode == "621" else decision(a, f, mode)
            result = measures(rows, d, b, "621")
            r = result["tramos"]["todas"]
            out = {
                j: result[j]
                for j in (
                    "fp",
                    "fpNuevo",
                    "fpEvitado",
                    "anticipa",
                    "anticipaNueva",
                    "anticipaEvitada",
                    "u2",
                )
            }
            out.update(
                {
                    j: r[j]
                    for j in (
                        "cifras",
                        "estricto",
                        "ganadas",
                        "perdidas",
                        "mae",
                        "maeComun",
                        "maeComun621",
                    )
                }
            )
            out["lentas"] = int(np.sum(np.isfinite(d) & (y >= 6)))
            data[k][mode] = out
        c = data[k]["627"]
        print(
            k,
            "ganadas/perdidas",
            c["ganadas"],
            c["perdidas"],
            "FP nuevos/evitados",
            c["fpNuevo"],
            c["fpEvitado"],
            "anticipa",
            c["anticipaNueva"],
            "ΔMAE",
            round(c["maeComun"] - c["maeComun621"], 4),
        )
    (HERE / "Desarrollo626.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
