"""Cambios en series de desarrollo previamente abiertas. No usar como réplica."""

import json

from decision611 import decide

from ajustar616 import CHECK, FIT, HERE, read
from decision617 import MODES
from decision617 import read as candidate
from evaluar618 import measures


def run():
    report = {}
    for name in FIT + CHECK:
        t, s, v, o, n, _, rows = read(name)
        b = decide(t, s, v, o, "612R")
        report[name] = {}
        for label in ("612R", *MODES):
            d = b if label == "612R" else candidate(t, s, v, o, n, label)
            q = measures(rows, d, b)
            a = q["tramos"]["todas"]
            report[name][label] = {
                k: q[k] for k in ["fp", "fpNuevo", "anticipa", "anticipaNueva"]
            }
            report[name][label].update(
                {k: a[k] for k in ["cifras", "estricto", "ganadas", "perdidas", "mae"]}
            )
        print(name, report[name]["618"])
    (HERE / "Desarrollo617.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
