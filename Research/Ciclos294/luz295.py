"""Separar una deriva de color sostenida de ruido y de cambios neutros de exposición."""

import numpy as np
from espacio288 import chunks
from reloj279 import AXIS


def describe(raw):
    stats = []
    for shift, support, _ in chunks(raw):
        # Agrupar cada par temporal para no amplificar fluctuaciones de un fotograma.
        change = shift[:, :, 6:].reshape(-1, 19, 2, 4, 3).mean(2)
        valid = support[:, :, 6:, :2].min(-1).reshape(-1, 19, 2, 4).min(2) > 0.04
        rg = change[..., 0] - change[..., 1]
        # Ajuste robusto con intercepto por testigo. El tiempo llega del rastreador.
        t = AXIS.reshape(19, 2).mean(1)[None, :, None]
        w = valid.astype(float)
        for _ in range(3):
            norm = w.sum(1, keepdims=True).clip(1.0e-6)
            center = t - (t * w).sum(1, keepdims=True) / norm
            avg = (rg * w).sum(1, keepdims=True) / norm
            slope = (center * (rg - avg) * w).sum(1, keepdims=True) / (
                center**2 * w
            ).sum(1, keepdims=True).clip(1.0e-5)
            residual = rg - avg - center * slope
            w = valid / np.sqrt(1 + (residual / 0.01) ** 2)
        excursion = slope[:, 0] * 9
        noise = np.median(abs(residual), 1)
        usable = (
            (valid.sum(1) >= 14)
            & (valid[:, :4].sum(1) >= 2)
            & (valid[:, -4:].sum(1) >= 2)
        )
        # Cuantificar si el desplazamiento se explica por el mismo signo de ganancia en R y G.
        delta = change[:, -4:].mean(1) - change[:, :4].mean(1)
        r, g, b = np.moveaxis(delta, -1, 0)
        turn = (r - b > 0.005) & (g - b < -0.005)
        z = excursion / np.hypot(0.006, 1.4826 * noise)
        stats.append(np.stack([excursion, noise, z, turn, usable], 2))
    return np.concatenate(stats)


def guard(stats):
    if not np.isfinite(stats).all():
        raise ValueError("Testigos no finitos")
    level, _, z, opposite, valid = np.moveaxis(stats, 2, 0)
    seen = (valid > 0) & (level > 0.025) & (z > 2.5)
    coherent = (seen.sum(1) >= 3) & ((seen & (opposite > 0)).sum(1) >= 1)
    linear = (seen & (z > 4)).sum(1) >= 3
    # La periferia puede cambiar junto con el tejido. Dos testigos en la
    # falange pueden corroborar por sí solos una deriva con giro de color.
    shaft = (valid > 0) & (opposite > 0) & (level > 0.02) & (z > 2)
    contrary = ((valid > 0) & (z < -2) & (level < -0.015)).any(1)
    return ((coherent | linear) & ~contrary) | (shaft[:, 1:].sum(1) >= 2)


if __name__ == "__main__":
    import pickle

    from reticula264 import raw
    from rutas282 import T

    with (T / "dev.pkl").open("rb") as f:
        a = pickle.load(f)[0]["a"]
    use = a["g"] != 167
    s = describe(raw("dev")[use])
    old = a["admitted"][use]
    veto = guard(s)
    print("Deriva en desarrollo", veto.sum(), "previos", int((veto & old).sum()))
    print("Testigos", np.quantile(s[old, :, 0], [0.5, 0.95, 0.99], axis=0))
