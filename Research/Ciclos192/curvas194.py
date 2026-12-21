"""Reconstrucción del déficit por perfiles de ajuste. Solo usa color registrado."""

from functools import lru_cache
import numpy as np
from fisica176 import optical_deficit
from datos192 import W, A, DEV
from datos186 import transform

TIMES = 0.5 + 0.25 * np.arange(38)
DATES = np.arange(0.5, 10.501, 0.125)
NAMES = ["lenta", "exponencial", "acelerada", "sigmoidea", "dosEscalas", "pausa"]


def shape(u):
    u = np.maximum(u, 0)
    # Todos los perfiles continuos satisfacen d(T90)=0,10.
    lo, hi = 0.0, 8.0
    for _ in range(30):
        m = (lo + hi) / 2
        if 0.65 * np.exp(-m / 0.5) + 0.35 * np.exp(-m / 1.8) > 0.1:
            lo = m
        else:
            hi = m
    paused = (u - (u - 0.32).clip(0, 0.24)) / 0.76
    return np.stack(
        [10 ** (-(u**a)) for a in (0.76, 1.0, 1.42, 1.94)]
        + [
            0.65 * np.exp(-m * u / 0.5) + 0.35 * np.exp(-m * u / 1.8),
            10 ** (-(paused**1.22)),
        ]
    )


@lru_cache
def templates():
    return shape(TIMES[None, :] / DATES[:, None])


def profile(y, sd, curves):
    # Mínimos cuadrados con amplitud y desplazamiento regularizados.
    # Se pondera más la señal tardía, sin imponer que la última muestra sea reposo.
    w = (0.4 + 0.6 * (TIMES / 4).clip(0, 1))[None, :] / (sd**2 + 0.022**2)
    c = curves.reshape(-1, 38).T
    aa = w @ (c * c) + 1 / 0.12**2
    ab = w @ c
    bb = w.sum(1, keepdims=True) + 1 / 0.024**2
    ya = (w * y) @ c + 1 / 0.12**2
    yb = (w * y).sum(1, keepdims=True)
    det = aa * bb - ab**2
    scale = (ya * bb - yb * ab) / det
    offset = (yb * aa - ya * ab) / det
    cost = (w * y**2).sum(1, keepdims=True) + 1 / 0.12**2 - scale * ya - offset * yb
    return cost, scale, offset


def fit(y, sd):
    base = templates()
    cost, amp, b = profile(y, sd, base)
    stops = profile(y, sd, np.maximum(base, 0.11))[0]
    rows = np.arange(len(y))
    i = cost.argmin(1)
    best = cost[rows, i]
    gap = (stops.min(1) - best).clip(-50, 50)
    by = cost.reshape(len(y), len(NAMES), len(DATES))
    times = DATES[by.argmin(2)]
    # Desacuerdo entre formas plausibles y anchura del conjunto de bajo coste.
    support = np.exp(-0.125 * (by.min(2) - best[:, None]))
    support /= support.sum(1, keepdims=True)
    center = (times * support).sum(1)
    spread = np.sqrt(((times - center[:, None]) ** 2 * support).sum(1))
    ok = by.min(1) - best[:, None] <= 4.0
    low = DATES[ok.argmax(1)]
    high = DATES[-1 - ok[:, ::-1].argmax(1)]
    fitted = base.reshape(-1, 38)[i] * amp[rows, i, None] + b[rows, i, None]
    end = y[:, -5:].mean(1)
    slope = y[:, -5:] @ np.array([-0.8, -0.4, 0, 0.4, 0.8])
    nominal = DATES[i % len(DATES)]
    features = np.column_stack(
        [
            nominal,
            center,
            spread,
            high - low,
            gap,
            best / 38,
            amp[rows, i],
            b[rows, i],
            end,
            slope,
            sd[:, -5:].mean(1),
            (end - fitted[:, -5:].mean(1)),
            (y[:, -5:] < 0.1).mean(1),
            times.std(1),
        ]
    )
    assert np.isfinite(features).all()
    return features, fitted, i // len(DATES)


def reconstruct(x):
    result = []
    for start in range(0, len(x), 128):
        block = x[start : start + 128]
        padded = np.zeros((len(block), 38, 244), "f")
        padded[:, :, 178:] = block[:, :, :66]
        y, sd = optical_deficit(padded)
        data, fitcurve, family = fit(y, sd)
        result.append((data, y, sd, fitcurve, family))
    return tuple(np.concatenate(seq) for seq in zip(*result))


if __name__ == "__main__":
    for k in DEV:
        with np.load(A / f"celdas{k}.npz") as f:
            phy = reconstruct(transform(f["x"]))[0]
            np.savez(W / f"curvas{k}.npz", phy=phy, keys=f["keys"])
            print(k, phy.shape, flush=True)
