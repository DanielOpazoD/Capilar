"""Adaptador experimental para un video terminado. Solo necesita imágenes, tiempos y la decisión previa."""

import numpy as np

from estabilidad67 import OFFSETS, protect
from evidencias67 import features
from inferir67 import load, run
from registro67 import register
from relevo67 import POLICY, apply, manifest, proposals, read, reader


class Lector67:
    """Entrada BGR de 48 × 80, muestreada desde el inicio a 4 Hz. Ensayado solo con el simulador."""

    def __init__(self):
        policy = read(POLICY)
        if policy["sources"] != manifest():
            raise ValueError("Los archivos no coinciden con la política de Capilar 67.")
        self.rule = policy["rule"]
        self.nets = [load(i) for i in range(3)]
        self.data = reader()

    def medir(self, frames, tiempos, *, previo):
        # Una abstención previa debe ser explícita. El lector no reemplaza una cifra ya emitida.
        if previo is not None:
            return previo
        x = np.asarray(frames)
        t = np.asarray(tiempos, dtype=float)
        if x.ndim != 4 or x.shape[1:] != (80, 48, 3) or x.dtype != np.uint8 or t.shape != (len(x),):
            raise ValueError("Se requieren imágenes BGR uint8 y una marca por fotograma.")
        if not len(x) or not np.isfinite(t).all() or np.any(np.diff(t) <= 0.0):
            return None
        t = t - t[0]
        # Mismo muestreo y límite que en entrenamiento. Faltas o duplicaciones impiden el rescate.
        if len(x) > 64 or np.max(np.abs(t - np.arange(len(t)) / 4)) > 0.05 + 1e-8 or t[-1] < 9.65:
            return None
        z, q = run(self.nets, x[None])
        args = (x, z[0], q[0], t)
        xy, _ = register(*args)

        def evidence(d):
            return dict(observation=features(*args, aligned=xy, shift=d))

        central = proposals([evidence(0.0)], self.data)[0]
        if apply(None, central, self.rule) is None:
            return None
        shifted = proposals([evidence(d) for d in OFFSETS], self.data)
        return protect(central, shifted, self.rule)
