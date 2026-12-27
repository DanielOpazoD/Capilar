"""Canal de contraste con respuesta unitaria al patrón medio cruce-detención."""

from regiones259 import edges
from rutas258 import T, ROOT, write
import numpy as np


def frame(x):
    # Un mismo vector incluye RGB de trece zonas y referencias sin usar las etiquetas.
    return np.concatenate(
        [
            x[:, :, 14:66]
            .reshape(len(x), 38, 13, 4)[:, :, :, :3]
            .reshape(len(x), 38, 39),
            x[:, :, :3],
            x[:, :, 7:10],
        ],
        2,
    ).astype(float)


def train_axis(x, p):
    y = frame(x)
    m, n, i, j = edges(p)
    # Contraste de tejido estimado en las tomas estáticas, sin mezclar las versiones movidas.
    dif = (y[p[:, 0], -8:] - y[p[:, 1], -8:]).mean((0, 1))
    d = dif / np.linalg.norm(dif)
    # Desplazamiento y luz se observan como cambios al mismo instante de la misma mano.
    dx = (y[n] - y[m]).reshape(-1, len(d))
    light = (y[p[:, 2]] - y[p[:, 0]]).reshape(-1, len(d))
    C = dx.T @ dx + 0.3 * light.T @ light
    w, V = np.linalg.eigh(C)
    pr = V[:, -3:]
    angle = float(np.arccos(np.linalg.norm(pr.T @ d).clip(0, 1)) * 180 / np.pi)
    unweighted = d.copy()
    fixed = np.linalg.solve(C + np.eye(len(d)) * np.trace(C) * 0.002, d)
    fixed /= fixed @ d
    return dict(plain=unweighted, corrected=fixed), angle


def extract(x, m):
    obs = -frame(x) @ np.column_stack([m["plain"], m["corrected"]])
    return obs


def summary(z, pairs):
    a, b, i, j = edges(pairs)
    rms = lambda x: np.sqrt((x**2).mean((0, 1))).tolist()
    return dict(
        motion=rms(z[b] - z[a]),
        outcome=rms(z[i, -8:] - z[j, -8:]),
        signed=(z[pairs[:, 0], -8:] - z[pairs[:, 1], -8:]).mean((0, 1)).tolist(),
    )


def profile(z, t):
    start = z[:, :2].mean(1)
    amp = np.hypot(start, 0.1)
    noise = np.hypot(np.diff(z, axis=1).std(1), 0.04)

    def at(dt):
        u = ((t + dt - 0.5) * 4).clip(0, 37)
        v = u.astype(int)
        r = np.arange(len(z))
        return z[r, v] + (z[r, (v + 1).clip(0, 37)] - z[r, v]) * (u - v)[:, None]

    return np.column_stack(
        [
            (start * 0.1 - z[:, -4:].mean(1)) / noise,
            (at(-0.75) - at(0.75)) / noise,
            (at(0) - at(1.5)) / noise,
            (z[:, -8:-4].mean(1) - z[:, -4:].mean(1)) / noise,
            start / noise,
            (at(0) - 0.1 * start) / amp,
            np.mean((z[:, -5:] < 0.1 * start[:, None]), 1),
        ]
    )


def train():
    data = np.load(T / "train.npz")
    model, angle = train_axis(data["profile"], data["pairs"])
    report = dict(angle=angle)
    np.savez(ROOT / "Eje260.npz", **model)
    for bank in ["train", "validation", "dev"]:
        d = np.load(T / (bank + ".npz"))
        z = extract(d["profile"], model)
        report[bank] = summary(z, d["pairs"])
        if bank == "dev":
            np.save(T / "eje.npy", z)
    write(ROOT / "Eje260.json", report)
    print(report)


if __name__ == "__main__":
    train()
