"""Transferencia de color entre superficies aprendida únicamente en controles nulos de entrenamiento."""

import numpy as np

from paneles558 import HERE, WORK


def hue(x):
    return x[..., 2] - x[..., 1]


def regressors(z):
    # No entran variables de las zonas observadas ni el tiempo. Relativo al cuadro de anclaje.
    shaft, scene = z[:, :, 39:42], z[:, :, 42:45]
    trust = z[:, :, 45:46]
    q = z[:, :, 47:48]
    base = np.concatenate([shaft, scene], 2)
    return np.concatenate(
        [
            base,
            base * trust,
            base * (trust > 0),
            base * q,
            base * abs(base).clip(0, 2),
            base * np.minimum(1, abs(shaft - scene).mean(2, keepdims=True)),
        ],
        2,
    )


def weight_fit(z):
    # Regresión robusta multicanal. Ninguna mano que se use para elegir el corte participa.
    x = regressors(z).reshape(-1, regressors(z).shape[-1]).astype(float)
    y = z[:, :, 36:39].reshape(-1, 3)
    good = (z[:, :, 51].ravel() > 0.05) & (
        z[:, 1:2, 51].repeat(z.shape[1], 1).ravel() > 0.05
    )
    w = good.copy()
    for step in range(7):
        q = (x * w[:, None]).T
        coef = np.linalg.solve(q @ x + np.eye(x.shape[1]) * 12, q @ y)
        e = np.linalg.norm(x @ coef - y, axis=1)
        w = good * np.minimum(1, 0.22 / e.clip(0.01))
    return coef.astype("f")


def train():
    with np.load(WORK / "nube/banco562.npz", allow_pickle=False) as f:
        u = f["entrena_label"][:, 0] == 0
        coef = weight_fit(f["entrena_x"][u])
    np.save(HERE / "Transferencia559.npy", coef)
    print(u.sum(), "controles nulos")


def reference(z):
    return (
        regressors(z) @ np.load(HERE / "Transferencia559.npy", allow_pickle=False)
    ).clip(-5, 5)


if __name__ == "__main__":
    train()
