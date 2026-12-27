"""Ensayo retrospectivo de reglas, sin datos nuevos del examen 612."""

import json

import numpy as np

from calibrar611 import DEV, PREV, load
from decision611 import decide
from evaluar612 import stats
from reconstruir610 import HERE


def run():
    dev = {}
    for k in DEV:
        t, s, v, f, _ = load(k)
        rows = json.loads((PREV / f"{k}.json").read_text())
        b = np.where(v & (s > 0.58), t, np.nan)
        dev[k] = {}
        for mode in ["607", "611T", "611S", "611B", "612"]:
            d = b if mode == "607" else decide(t, s, v, f, mode)
            a = stats(rows, d, b)
            dev[k][mode] = a
            m = a["tramos"]["todas"]
            print(
                k,
                mode,
                m["cifras"],
                m["estricto"],
                round(m["mae"] or 0, 4),
                a["fp"],
                a["fpNuevo"],
                a["anticipaNueva"],
            )
    (HERE / "Desarrollo611.json").write_text(
        json.dumps(dev, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
