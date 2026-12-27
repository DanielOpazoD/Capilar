"""Segunda iteración de desarrollo. Perturbar las observaciones por igual en las ocho escenas."""

import numpy as np
from observacion576 import C, R

from datos602 import BLOCKS, generate_all
from extraer602 import paths

T = np.arange(101) / 10.0
ZONES = np.vstack((C, R))


def vary(rng, z, q):
    # Ganancia y movimiento de la luz con fase ajena al reloj del tejido.
    t = T[:, None]
    spectrum = rng.uniform(-1, 1, 3)
    phase = rng.uniform(-np.pi, np.pi)
    envelope = np.sin(t * rng.uniform(0.35, 2.4) + phase)
    spot = np.exp(
        -rng.uniform(0.5, 4.0)
        * (
            (ZONES[:, 0] - 0.56 * envelope) ** 2
            + (ZONES[:, 1] - rng.uniform(-0.5, 0.5)) ** 2
        )
    )
    brightness = (
        rng.uniform(0.01, 0.12)
        * spot
        * (1 - np.exp(-t / 0.9))
        * np.cos(0.36 * t + phase)
    )
    z[:, 20:] += brightness[None, :, :, None] * spectrum
    # Aproximación de variación espacial de contraste y persistencia del sensor.
    q[:, 20:] -= brightness * rng.uniform(0.1, 0.9)
    for arr in (z, q):
        beta = rng.uniform(0.015, 0.225)
        arr[:, 21:] = (1 - beta) * arr[:, 21:] + beta * arr[:, 20:-1]
        arr[:, 1:20] = (1 - beta) * arr[:, 1:20] + beta * arr[:, :19]
    return z, q


def main():
    BLOCKS["amplia"] = (6100000, 4096)
    generate_all("amplia")
    for i, path in enumerate(paths("amplia")):
        with np.load(path) as f:
            out = dict(f)
        rng = np.random.default_rng([604, i])
        for j in range(0, len(out["z"]), 8):
            if rng.random() < 0.50:
                vary(rng, out["z"][j : j + 8], out["q"][j : j + 8])
        np.savez(path, **out)


if __name__ == "__main__":
    main()
