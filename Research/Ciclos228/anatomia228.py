"""Validación local de desoclusión. No autoriza fecha de recuperación."""

import numpy as np
from anatomia222 import analyze as previous, templates


def anatomy(a, b, point):
    # Reajustar orientación y radio, pero mantener fija la identidad espacial.
    pattern = templates()
    xy = (pattern[:, :, :2] + point).round().astype(int)
    valid = ((xy >= 0) & (xy < np.array([48, 80]))).all((1, 2))
    if not valid.any():
        return None
    x, y = xy[valid].transpose(2, 0, 1)
    u, v = a[y, x], b[y, x]

    def edge(p):
        d = np.sqrt(np.mean((p[:, :19] - p[:, 19:38]) ** 2, 2))
        d = d / (d + 15)
        side = np.minimum(d[:, 11:15].mean(1), d[:, 15:].mean(1))
        arc = d[:, :11].mean(1)
        skin = np.median(p[:, :11], 1)
        body = np.median(p[:, 38:], 1)
        continuity = 1 / (1 + np.mean((skin - body) ** 2, 1) / 63**2)
        return (0.60 * arc + 0.40 * side) * continuity

    before, after = edge(u), edge(v)
    i = after.argmax()
    delta = (b - a) - np.median(b - a, (0, 1))
    change = np.linalg.norm(delta, axis=2)
    scale = max(np.quantile(change, 0.95), 15.0)
    inside = change[y[i, :11], x[i, :11]]
    outside = change[y[i, 19:30], x[i, 19:30]]
    base = change[y[i, 38:], x[i, 38:]]
    # El cuerpo debe continuar donde estaba y el extremo debe haber estado cubierto.
    return dict(
        center=np.asarray(point).tolist(),
        radius=float(pattern[valid][i, 0, 2]),
        outline=float(after[i]),
        emergence=float(after[i] - before[i]),
        body=float(np.median(base) / scale),
        tip=float(np.median(inside) / scale),
        outside=float(np.quantile(outside, 0.75) / scale),
    )


def describe(t, x, r=None):
    if r is None:
        r = previous(t, x)
    z = dict(
        t=r["t"],
        old=r["accepted"],
        gain=r.get("gain", 0.0),
        spread=r.get("spread", 999.0),
        margin=r.get("margin", 0.0),
    )
    if not r.get("focused", {}).get("xy"):
        return z
    d = t - r["t"]
    a = np.median(x[(d >= -0.320001) & (d < -0.050001)], 0).astype("f")
    b = np.median(x[(d >= 0.42 - 1e-6) & (d <= 0.70 + 1e-6)], 0).astype("f")
    for k in ["focused", "post"]:
        z[k] = anatomy(a, b, r[k]["xy"])
    z["prior"] = r["prior"]
    z["gap"] = float(np.linalg.norm(np.subtract(r["post"]["xy"], r["prior"])))
    return z


def choose(z):
    if not z.get("focused") or not z.get("post"):
        return None
    f, p = z["focused"], z["post"]
    # Elegir la otra silueta solo si se está descubriendo, con falange quieta.
    visible = (
        p["outline"] > 0.65
        and p["emergence"] > 0.20
        and p["body"] < 0.14
        and p["tip"] > 0.55
        and z["margin"] > 0.025
    )
    resolves = (
        visible
        and z["gain"] > 0.6
        and p["tip"] > 1.55 * f["tip"]
        and p["emergence"] > f["emergence"] + 0.04
        and z["gap"] > 6.0
    )
    if resolves:
        return "post"
    if z["old"]:
        return "focused"
    if visible and z["gain"] > 0.7 and z["gap"] < 12.0:
        return "post"
    # La forma anatómica de una punta real puede ser más nítida que la predicción.
    if (
        p["outline"] > 0.8
        and p["emergence"] > 0.12
        and p["body"] < 0.18
        and z["margin"] > 0.1
        and z["gain"] > 0.1
        and z["gap"] < p["radius"]
        and p["outside"] > 0.5
    ):
        return "post"
    return None
