"""Detectar una transición sin reposo inicial sin usarla para calcular una cifra."""

import numpy as np
from prefijos219 import c
from rutas216 import ROOT, write


def localize(t, x):
    if len(t) < 12 or t[-1] - t[0] < 1.1:
        return None
    # Descontar exposición común e imponer estabilización después del desplazamiento.
    x0 = x.astype("f")
    j = np.arange(len(t))
    lag = np.searchsorted(t, t - 0.17)
    d = c.energy(x0 - x0[lag])
    feasible = (t - t[0] > 0.45) & (t[-1] - t > 0.40)
    if not feasible.any():
        return None
    k = int(np.argmax(np.where(feasible, d, -1)))
    left = (t >= t[k] - 0.52) & (t < t[k] - 0.22)
    right = (t >= t[k] + 0.14) & (t < t[k] + 0.40)
    if min(left.sum(), right.sum()) < 3:
        return None
    a = np.median(x0[left], 0)
    b = np.median(x0[right], 0)
    contrast = c.energy((b - a)[None])[0]
    dist = c.energy(x0 - a)
    noise = np.quantile(dist[left], 0.9)
    drift = np.median(c.energy(x0[right] - b))
    if contrast < max(6.0, 2.3 * noise, 2.3 * drift) or d[k] < max(
        4.0, 0.28 * contrast
    ):
        return None
    near = (t >= t[k] - 0.34) & (t <= t[k] + 0.08)
    out = dist > max(2.7, 0.085 * contrast, 1.35 * noise)
    begin = np.flatnonzero((near & out)[:-1] & out[1:])
    if not len(begin):
        return None
    first = max(0, begin[0] - 1)
    # Reconstrucción con una secuencia corta, sin asumir una entrada del operador.
    indices = c.at(t, np.linspace(t[k] - 0.5, t[k] + 0.4, 18))
    images = x[np.pad(indices, (0, 34), mode="edge")]
    z = c.atlas80.run(c.tracker(), images[None])[0][0]
    vis = z[:, :18, :, 2].mean(axis=(0, 2))
    pre = float(np.median(vis[:6]))
    post = float(np.median(vis[-5:]))
    return dict(
        motion=float(t[first]),
        before=pre,
        after=post,
        supported=bool(pre < 0.55 and post > 0.55 and post - pre > 0.2),
    )


def audit():
    from prefijos219 import folders
    from rutas216 import read
    from hashlib import sha256

    rows = []
    for i, path in enumerate(list(folders())[:80]):
        r = read(path)[i % 2]
        file = path.parent / "clips" / (r["key"] + ".mp4")
        assert sha256(file.read_bytes()).hexdigest() == r["sha"]
        t, x = c.atlas80.decode(file)
        onset = r["start"]
        use = (t >= onset - 1.2 - 0.2 * (i % 4)) & (t <= onset + 1.4)
        t, x = t[use], x[use]
        reference = onset - t[0]
        t = t - t[0]
        original = localize(t, x)
        assert not localize(t, np.broadcast_to(x[:1], x.shape))
        reverse = localize(t[-1] - t[::-1], x[::-1])
        rows.append(
            dict(
                key=r["key"],
                reference=float(reference),
                original=original,
                reverse=reverse,
            )
        )
    write(ROOT / "Movimiento.json", rows)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        print(localize(*c.atlas80.decode(sys.argv[1])))
    else:
        audit()
