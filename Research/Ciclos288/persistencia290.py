"""Verificación retrospectiva de cada trayectoria óptica sin etiquetas ni pares."""

from functools import lru_cache

import numpy as np
from reloj279 import AXIS, crossings

from ajuste289 import REFS, models, predict
from espacio288 import chunks, corrected


@lru_cache(None)
def weights():
    return models()


def evidence(raw):
    blocks = []
    for m in chunks(raw, size=256):
        shift, support, _ = m
        # Deriva cromática de las cuatro referencias respecto del comienzo visible.
        ref = shift[:, :, 6:, 0] - shift[:, :, 6:, 1]
        diff = ref[:, -4:].mean(1) - ref[:, :4].mean(1)
        drift = np.median(diff, 1)
        agree = (np.sign(drift[:, None]) * diff > np.log(1.03)).sum(1)
        channels = shift[:, -4:, 6:].mean(1) - shift[:, :4, 6:].mean(1)
        r, g, b = np.moveaxis(channels, -1, 0)
        # Cambio de ganancia de la cámara. Quitar el azul evita confundir
        # un cambio de exposición neutro con una rotación rojo-verde.
        chromatic = (r - b > 0.01) & (g - b < -0.01) & (diff > 0.04)
        visible = support[:, :, 6:].min(3) > 0.04
        enough = (visible[:, :4].sum(1) >= 2) & (visible[:, -4:].sum(1) >= 2)
        out = {"drift": drift, "agree": agree, "votes": (chromatic & enough).sum(1)}
        for name, w in zip(REFS, weights(), strict=True):
            x, valid, c = corrected(m, name)
            curve = predict(x.reshape(-1, x.shape[2]), w).reshape(x.shape[:2])
            first, last = crossings(curve)
            # Dos tramos contiguos y sin muestras compartidas de 0,75 s.
            windows = curve[:, -6:].reshape(-1, 2, 3)
            early = c[:, :3, :4].mean(1)
            after = c[:, -6:, :4].reshape(-1, 2, 3, 4).mean(2)
            # El mismo cuadrante debe mostrar blanqueamiento y recuperación sostenida.
            seen = (support[:, :3, :4, :2].min(3) > 0.04).sum(1) >= 2
            late = (support[:, -6:, :4, :2].min(3) > 0.04).reshape(-1, 2, 3, 4)
            seen &= (late.sum(2) >= 2).all(1)
            matched = seen & (early > 0.01) & (after.max(1) < 0.20 * early)
            out[name] = curve
            out[name + "_checks"] = np.column_stack(
                [
                    first,
                    last,
                    windows.mean(2).max(1),
                    matched.sum(1),
                    valid[:, -6:].reshape(-1, 2, 3).sum(2).min(1),
                    valid[:, :3].sum(1),
                    windows.mean(2)[:, 1] - windows.mean(2)[:, 0],
                ]
            )
        blocks.append(out)
    return {k: np.concatenate([b[k] for b in blocks]) for k in blocks[0]}


def support(ev, date):
    limits = []
    accepted = []
    for name in REFS:
        first, last, high, n, late, early, rebound = ev[name + "_checks"].T
        limits.append(last)
        accepted.append(
            (first > 0.5)
            & (last < AXIS[-6] - 0.125)
            & (last - first <= 0.75)
            & (high < 0.10)
            & (n >= 3)
            & (late >= 2)
            & (early >= 2)
            & (rebound <= 0.025)
        )
    times = np.column_stack(limits)
    distance = abs(times - date[:, None]).max(1)
    disagreement = np.ptp(times, 1)
    return np.logical_and.reduce(accepted), distance, disagreement, times


if __name__ == "__main__":
    from reticula264 import labels, raw
    from rutas282 import BUILD

    for k in ["validation", "dev"]:
        y = labels(k)
        a = raw(k)
        ev = evidence(a)
        np.savez(BUILD / "ciclos288" / (k + ".npz"), **ev)
        near = abs(y - 0.1) < 0.04
        a, b = (ev[r] for r in REFS)
        same = near & (abs(a - b) < 0.01)
        print(
            k,
            len(y),
            int(near.sum()),
            int(same.sum()),
            int(
                (same & ((a - 0.1) * (y - 0.1) < 0) & ((b - 0.1) * (y - 0.1) < 0)).sum()
            ),
        )
        for r in REFS:
            print(
                r,
                abs(ev[r] - y)[near].mean(),
                np.quantile(ev[r + "_checks"][:, 2], [0.1, 0.5, 0.9]),
            )
