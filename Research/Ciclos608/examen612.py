"""Emitir y congelar decisiones antes de comparar las etiquetas de la réplica."""

import json

import numpy as np

from auditar610 import summary
from decision611 import decide
from evaluar612 import write
from generar612 import BANKS, WORK


def apply(name):
    with np.load(WORK / f"{name}_607.npz") as a:
        t, s, v, b = [a[k] for k in ("t", "score", "valid", "d")]
    np.testing.assert_array_equal(b, np.where(v & (s > 0.58), t, np.nan))
    with np.load(WORK / f"{name}_indicadores.npz") as a:
        f = dict(a)
    for mode in ("612", "611S", "611T", "611B"):
        d = decide(t, s, v, f, mode)
        if mode in ("611S", "611T"):
            assert not (np.isfinite(d) & ~np.isfinite(b)).any()
        np.save(WORK / f"{name}_{mode}.npy", d)


if __name__ == "__main__":
    for name in BANKS:
        apply(name)
    (WORK / "Color612.json").write_text(
        json.dumps(summary(BANKS), indent=2, allow_nan=False) + "\n"
    )
    for mode in ("612", "611S", "611T", "611B"):
        write(WORK, mode, list(BANKS))
