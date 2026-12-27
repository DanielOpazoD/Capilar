"""Ajuste independiente del tiempo. Solo contrasta el color respecto al reposo."""

import numpy as np
from luz355 import adjusted, settings

from red367 import BINS


def library():
    # Cero en el reposo. Sin ajustar una meseta libre que absorba la detención.
    times = np.arange(10, 100, dtype=float) / 10
    u = np.exp(
        -np.log(10)
        * (BINS[None, None, :] / times[None, :, None])
        ** np.array([0.65, 1, 1.5, 2.2])[:, None, None]
    )
    decay = u.reshape(-1, 38)
    alternatives = np.vstack(
        [decay] + [np.maximum(decay, h) for h in (0.101, 0.105, 0.11, 0.12, 0.18)]
    )
    return np.tile(times, 4), (
        alternatives / np.linalg.norm(alternatives, axis=1, keepdims=True)
    ).astype("f")


def kinetic(z):
    t, w = library()
    # Cada zona admite amplitud propia positiva. Usar el eje G/B ya corregido contra R.
    observed = adjusted(z, settings()) @ np.array([0.74, 0.26])
    correction = 1 - np.exp(-BINS / 1.8)
    results = []
    for first in range(0, len(observed), 32):
        signal = observed[first : first + 32]
        n = len(signal)
        low = np.maximum(0.6, z["noise"][first : first + n])
        variants = (
            signal[None]
            + np.array([0, -0.65, 0.65])[:, None, None, None]
            * correction[None, None, :, None]
        )
        x = (variants / low[None, :, None, None]).transpose(0, 1, 3, 2).astype("f")
        # SSE = constante menos energía proyectada, con amplitud positiva.
        score = (
            np.square(np.maximum(0, x.reshape(-1, 38) @ w.T))
            .reshape(3, n, 13, -1)
            .mean(2)
        )
        score = score.reshape(3, n, 6, len(t))
        fit = score[:, :, 0]
        stops = score[:, :, 1:]
        difference = fit.max(2) - stops.max((2, 3))
        best = t[fit.argmax(2)]
        for j in range(n):
            results.append(
                {
                    "physical": float(best[0, j]),
                    "minPhysical": float(best[:, j].min()),
                    "maxPhysical": float(best[:, j].max()),
                    "evidence": float(difference[0, j]),
                    "worst": float(difference[:, j].min()),
                    "best": float(difference[:, j].max()),
                }
            )
    return results


if __name__ == "__main__":
    import json

    from banco366 import B
    from perfiles366 import TAGS, get

    for tag in TAGS:
        rr, z = get(tag)
        d = kinetic(z)
        (B / f"fisica_{tag}.json").write_text(
            json.dumps(
                {r["key"]: a for a, r in zip(d, rr, strict=True)}, allow_nan=False
            )
        )
        print(tag, len(d), flush=True)
