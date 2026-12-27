"""La proyección y la textura se comprueban con respecto al original en cada imagen."""

import numpy as np


class Identity:
    def __init__(self, diameter):
        self.d = diameter
        self.previous = None
        self.last = None

    def update(self, estimate, t):
        if self.last is not None and t <= self.last:
            raise ValueError("Orden de cuadros")
        if estimate is None:
            self.last = t
            self.previous = None
            return False
        p, q = estimate
        # Las correlaciones usan huecos distintos, pero comparten error óptico.
        plausible = (
            np.isfinite(p).all()
            and np.isfinite(q).all()
            and q[:3].mean() > 0.90
            and q[:3].min() > 0.78
            and q[3] > 0.44
            and q[4] < 1.64
            and q[5] < 0.75
        )
        # Tras perder el registro se confirma durante dos imágenes consecutivas.
        accepted = plausible and (
            self.last is None
            or (
                self.previous is not None
                and t - self.last <= 0.10001
                and np.linalg.norm(self.previous - p[0]) < 0.19 * self.d
            )
        )
        self.previous = p[0].copy() if plausible else None
        self.last = t
        return bool(accepted)
