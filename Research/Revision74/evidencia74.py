"""Los modelos solo reciben las observaciones previas al cierre de la ventana."""

import numpy as np

GRID = 0.50 + 0.25 * np.arange(38)


def aggregate(y):
    # Igual peso a cada familia aunque haya votos muy correlacionados por configuración.
    u = y.reshape(11, 3, -1)
    return np.median(u, axis=0)


def signal(pred, curve, colors, altered):
    fam = aggregate(pred)
    stress = aggregate(altered)
    f = np.median(fam, 0)
    s = np.median(stress, 0)
    direct = float(f[1])
    second = float(f[2])
    t = 0.60 * direct + 0.40 * second
    clock = 0.60 * pred[:, 1] + 0.40 * pred[:, 2]
    spread = float(np.ptp(0.60 * fam[:, 1] + 0.40 * fam[:, 2]))
    z = float(0.6 * f[0] + 0.4 * min(fam[:, 0]))
    stable = float(0.6 * s[0] + 0.4 * min(stress[:, 0]))
    confidence = float(f[10])
    duration = float(s[1] * 0.6 + s[2] * 0.4)
    # Al menos medio segundo posterior al punto estimado, nunca consultar después de 9,75 s.
    anchor = float(np.clip(t + 0.75, GRID[0], GRID[-1]))
    d, st, seen = [float(np.interp(anchor, GRID, c)) for c in curve.T]
    return dict(
        direct=direct,
        distribution=second,
        t=t,
        offset=abs(direct - second),
        deviation=float(np.median(abs(clock - t))),
        span=spread,
        weakest=float(min(fam[:, 0])),
        evidence=z,
        stress=stable,
        shift=abs(duration - t),
        remaining=float(f[3]),
        upper=float(f[3] + f[5]),
        width=float(f[6]),
        error=float(f[7]),
        riskTime=float(f[9]),
        crossing=confidence,
        priorCross=float(f[11]),
        terminal=float(f[13]),
        atAnchor=d,
        probability=st,
        status=seen,
        rb=float(colors[0]),
        green=float(colors[1]),
        rgb=float(colors[2]),
        deficit=curve[:, 0].astype(float).tolist(),
        survival=(1 - curve[:, 1]).astype(float).tolist(),
    )


def review(x, original, start, mode):
    previous = original["t90"]
    if x is None:
        return previous
    delta = start - original["onset"]
    z = x["t"] + delta
    if not 0.5 <= z <= 10:
        return previous
    prior = float(np.interp(previous - delta, GRID, x["deficit"]))
    # El umbral de déficit impide alargar una cifra corta cuando la señal ya se recuperó.
    if previous < 5.5 and z > previous + 0.35 and prior <= 0.10:
        return previous
    if mode == "directo":
        return z
    if mode == "distribucion":
        return max(0.5, min(10, x["distribution"] + delta))
    if mode == "prudente":
        if x["offset"] > 0.65 or x["span"] > 0.85 or x["error"] > 0.72:
            return 0.55 * previous + 0.45 * z
        return z
    raise ValueError(mode)
