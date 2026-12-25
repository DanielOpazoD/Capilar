"""Curva de desarrollo de especificidad para la comprobación cromática."""

import json

import numpy as np

from banco596 import HERE, WORK
from calibrar598 import data
from contraste600 import conservative
from decision598 import criterion
from evaluar599 import stats


def calibrate():
    table = []
    for name in ("ajuste", "piloto"):
        _y, _k, g = data(name)
        rows = json.loads((WORK / f"{name}.json").read_text())
        v = np.load(WORK / f"{name}_contraste.npy")
        for m in range(51):
            rule = {**criterion(), "consenso": m / 100}
            t = conservative(g[rule["grupo"]], rule, v)
            s = stats(rows, t, t)
            table.append(
                [name, m, s["llegadas"]["aciertos"], s["fp"], s["anticipa"], s["bruto"]]
            )
            if m % 3 == 0:
                print(*table[-1])
    # Dos alarmas de cualquier tipo cuestan cuatro aciertos en el recuento bruto.
    # Buscar una franja estable cerca de su máximo, con tasa de FP <= 1 % en ajuste.
    a = np.asarray([t[1:] for t in table if t[0] == "ajuste"])
    ok = (a[:, 2] <= 25) & (a[:, 3] <= 1)
    z = np.convolve(a[:, 4], np.ones(5) / 5, "same")
    cut = int(np.argmax(np.where(ok, z, -np.inf)))
    if not ok[cut]:
        raise ValueError("Sin calibración admisible")
    return {**criterion(), "consenso": cut / 100}


if __name__ == "__main__":
    rule = calibrate()
    print(rule)
    (HERE / "Criterio600R.json").write_text(json.dumps(rule, indent=2) + "\n")
