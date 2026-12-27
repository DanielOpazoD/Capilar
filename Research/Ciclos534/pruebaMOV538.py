"""Diagnóstico local de saturación. No exporta fotogramas ni valida el T90."""

import numpy as np
from sensor534 import read
from malla535 import sample
from optica538 import fit, traces

if __name__ == "__main__":
    import sys

    x, m = sample(*read(sys.argv[1]))
    n = np.flatnonzero(x[:, 140])[-1] + 1
    if n < 19:
        raise ValueError("Clip insuficiente")
    x = x[:n]
    s, v, _ = traces(x)
    w = x[7:, 99:124].min(0) > 0.35
    print("Zonas de 0 a 24 con soporte continuo", np.flatnonzero(w))
    print(
        "Porción de muestras por canal BGR a partir de 250",
        (x[:, :99].reshape(n, 33, 3)[:, :25] >= 250).mean((0, 1)),
    )
    for name, d in [
        ("todas", np.median(v[:, :, 1], 1)),
        ("dinámica", s[:, 1]),
        ("fija", v[:, w, 1].mean(1) if w.any() else None),
    ]:
        if d is not None:
            print(
                name,
                dict(
                    zip(
                        [
                            "tiempo de ajuste",
                            "residuo",
                            "frente a rampa",
                            "frente a parada",
                            "asíntota",
                            "amplitud",
                        ],
                        fit(d),
                    )
                ),
            )
