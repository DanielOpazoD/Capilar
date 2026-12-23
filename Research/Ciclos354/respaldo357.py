"""El respaldo se estima a partir de un solo video y las variaciones de sus referencias."""

import numpy as np

from luz355 import adjusted


def rank_tail(z, cfg):
    # Pérdida de contraste entre las ventanas 7–7,75 s y 9–9,75 s.
    # Construir 200 cambios de referencia como si el tejido se hubiera congelado.
    s = adjusted(z, cfg) @ np.array([0.74, 0.26])
    center = np.median(s, axis=2)
    anchors = z["ref"].reshape(len(s), 38, 5, 3)[:, :, :2]
    ext, shaft = np.moveaxis(anchors @ np.array([-1.0, 0.74, 0.26]), 2, 0)
    drift = ext - shaft
    local = s - center[:, :, None]

    def diff(x):
        return x[:, 26:30].mean(1) - x[:, 34:38].mean(1)

    signal = diff(center)
    # Cambios por bloques tardíos conservan el orden temporal dentro de cada segmento.
    rng = np.random.default_rng(357)
    a = rng.integers(18, 27, 200)
    b = a + 8
    idx = rng.integers(0, 13, 200)
    flip = rng.choice([-1, 1], (1, 200))

    def block(x, starts):
        return sum(x[:, starts + j] for j in range(4)) / 4

    loc = diff(local)[:, idx]
    nuisance = flip * ((block(drift, a) - block(drift, b)) * 0.5 + loc)
    return {
        "advance": signal,
        "rank": np.mean(signal[:, None] > nuisance, 1),
        "coherence": np.mean(diff(s) > 0, axis=1),
        "referenceNoise": np.median(abs(nuisance), 1),
        "residual": center[:, -4:].mean(1),
        "optical": np.median(ext[:, -8:], 1),
        "drift": np.median(abs(ext - shaft), 1),
    }


def strength(m):
    # Confirmar con las réplicas, el reloj anterior y ambas perturbaciones de luz.
    spread = m["high"] - m["low"]
    return (
        0.55 * m["supportNew"]
        + 0.45 * m["minScore"]
        - 0.55 * spread
        - 0.4 * m["sigma"]
        - 0.35 * m["disp"]
        - 0.3 * abs(m["clock"] - m["t"])
        - 0.5 * m["error"]
    )


def long_evidence(m):
    return min(m["low8"], m["late8"]) - 0.5 * (m["high"] - m["low"]) - 0.3 * m["sigma"]


def supported(m):
    return bool(
        m["valid"]
        and m["support"] >= 0.5
        and m["clip"] < 0.50
        and m["snr"] >= 3
        and m["fraction"] >= 0.5
        and m["conflict"] < 5
    )


def stable(m):
    return (
        supported(m)
        and m["high"] - m["low"] < 0.5
        and m["snr"] >= 4
        and m["sigma"] < 0.6
        and m["disp"] < 0.65
        and m["error"] < 1.0
        and abs(m["clock"] - m["t"]) < 1.25
    )
