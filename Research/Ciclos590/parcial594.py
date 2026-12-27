"""Sensibilidad del diagnóstico con 10–12 zonas disponibles en reposo."""

import numpy as np

from banco590 import WORK
from espectro592 import physical
from nativo594b import samples
from optica590 import observe


def partial():
    with np.load(WORK / "cuadros_x.npz") as f:
        a = f["optica"]
    x = a.copy()
    for i, (*_, z, q, pos) in enumerate(samples()):
        try:
            x[i] = observe(z, q, pos, partial=True)
        except ValueError:
            continue
        if np.isfinite(z).all():
            np.testing.assert_array_equal(x[i], a[i])
    np.savez(WORK / "parcial_x.npz", optica=x)
    np.savez(WORK / "parcial_fisica.npz", **physical(x))


if __name__ == "__main__":
    partial()


def stress():
    # Sensibilidad en tomas completas, sin selección por calidad de la predicción.
    from nativo594 import samples as full

    for name, mask in (("menos1", [4]), ("menos3", [4, 9, 12])):
        values = []
        for *_, z, q, pos in full():
            if np.isfinite(z).all() and np.isfinite(q).all():
                z = z.copy()
                q = q.copy()
                z[:, mask] = np.nan
                q[:, mask] = np.nan
                values.append(observe(z, q, pos, partial=True))
            else:
                values.append(np.zeros((101, 24), "f"))
        x = np.stack(values)
        np.savez(WORK / f"{name}_x.npz", optica=x)
        np.savez(WORK / f"{name}_fisica.npz", **physical(x))
