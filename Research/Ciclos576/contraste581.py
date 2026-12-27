"""Competencia por el gradiente entre un cambio de fase y un desplazamiento de luz."""

import numpy as np

from sombra581 import evidence


def signals(x, d, shape):
    a = x.astype(float)
    n, k = a.shape[:2]
    times = np.arange(k)[None, :] * 0.1
    f = 10 ** (-((times / d[:, None]) ** shape[:, None]))
    # Mantener la parte invariable y la que se mueve con el contraste medio en las dos hipótesis.
    base = np.stack([np.ones_like(f), a[:, :, 26]], 2)
    target = a[:, :, 29:31]

    def remove(z):
        bt = base.transpose(0, 2, 1)
        return z - base @ np.linalg.solve(bt @ base + np.eye(2) * 1e-9, bt @ z)

    y = remove(target)

    def cost(u):
        z = remove(u)
        m = z.transpose(0, 2, 1)
        r = y - z @ np.linalg.solve(m @ z + np.eye(z.shape[2]) * 1.0e-9, m @ y)
        return np.maximum(1e-9, np.sum(r**2, axis=(1, 2)))

    bio = cost((f * (1 - f))[:, :, None])
    alt = []
    for rate in np.geomspace(0.40, 5.0, 24):
        wave = times * rate
        alt.append(cost(np.stack([np.sin(wave) * f, np.cos(wave) * f], 2)))
    light = np.min(alt, axis=0)
    # Bloques de un segundo de textura local. Un cambio aditivo puede alterar el contraste
    # persistentemente aun cuando el color se parece a una recuperación completa.
    tex = a[:, :, 40] / np.maximum(a[:, 0, 57:58], 0.2)
    blocks = tex[:, 1:].reshape(n, -1, 10).mean(2)
    sustained = np.max(abs(blocks), 1)
    noise = np.mean(a[:, :, 41], 1) / np.maximum(a[:, 0, 57], 0.2)
    texture = np.sqrt((np.diff(tex, axis=1) ** 2).mean(1) / 2)
    return {
        "S": evidence(a)["S"],
        "difference": k * np.log(light / bio),
        "sustained": sustained,
        "drift": np.ptp(blocks, 1),
        "noise": noise,
        "rapid": texture,
    }


def build(x, q, choose):
    out = {
        k: np.full(len(x), np.nan)
        for k in ("S", "difference", "sustained", "drift", "noise", "rapid")
    }
    for idx in np.array_split(np.flatnonzero(choose), max(1, len(x) // 256)):
        if not len(idx):
            continue
        for k, v in signals(x[idx], q["d"][idx], q["shape"][idx]).items():
            out[k][idx] = v
    return out


def main(name):
    from observacion576 import WORK as w

    d = np.load(w / f"{name}_decisiones.npz")
    for i, c in enumerate(["x", "largo"]):
        x = np.load(w / f"{name}_x.npz")[c]
        q = dict(np.load(w / f"{name}_{i}experto.npz"))
        take = (
            q["valid"]
            & np.isfinite(x).all((1, 2))
            & (d["indice" + str(8 + 2 * i)] > 0.50)
        )
        np.savez(w / f"{name}_{i}luz.npz", **build(x, q, take))


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        main(name)
        print(name, flush=True)
