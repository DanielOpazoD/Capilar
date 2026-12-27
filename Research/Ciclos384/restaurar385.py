"""Estimador retrospectivo del contraste RGB previo al codificador. Sin etiquetas T90."""

import numpy as np

T = 0.5 + np.arange(38) / 4
TAIL = T >= 8
WEIGHTS = [-1.0, 0.74, 0.26]


def channels(rgb):
    """Una trayectoria de 39 parches 17x17 RGB. La primera muestra es el reposo."""
    a = np.asarray(rgb, dtype=float)
    if (
        a.shape != (39, 17, 17, 3)
        or not np.isfinite(a).all()
        or a.min() < 0
        or a.max() > 255
    ):
        raise ValueError("Se requieren 39 parches RGB válidos")
    y, x = np.mgrid[-8:9, -8:9]

    def sample(width):
        w = np.exp(-(x * x + y * y) / (2 * width * width))
        c = np.einsum("tijc,ij->tc", a, w / w.sum())
        return 100 * np.log((c[1:] + 0.5) / (c[:1] + 0.5))

    center = sample(2.5)
    small = sample(1.25)
    large = sample(4.5)
    delta = center @ WEIGHTS

    # El ajuste es acausal, con ventanas de los dos lados y extremos replicados.
    def smooth(v):
        pad = np.pad(v, ((1, 1), (0, 0)), mode="edge")
        return 0.25 * pad[:-2] + 0.5 * pad[1:-1] + 0.25 * pad[2:]

    dt = smooth(center) - center
    luma = np.array([0.299, 0.587, 0.114])
    return delta, np.column_stack(
        [center, small - center, large - center, dt, np.abs(dt @ luma)]
    )


def fit(arms, target):
    """Aprender el residuo RGB y su diferencia entre los dos desenlaces por mano."""
    a = np.asarray(arms, float)
    y = np.asarray(target, float)
    if (
        a.ndim != 4
        or a.shape[1:3] != (2, 38)
        or y.shape != a.shape[:-1]
        or len(a) < 2
        or not np.isfinite(a).all()
        or not np.isfinite(y).all()
    ):
        raise ValueError("Muestras de entrenamiento inválidas")
    # Sin intercepto para conservar la señal de un video constante.
    scale = a.std((0, 1, 2)).clip(min=0.05)
    xn = a / scale
    # Término auxiliar para preservar pequeñas diferencias al final.
    d = (xn[:, 1] - xn[:, 0])[:, TAIL]
    u = (y[:, 1] - y[:, 0])[:, TAIL]
    f = xn.reshape(-1, len(scale))
    g = d.reshape(-1, len(scale))
    alpha = 0.05
    lhs = f.T @ f / len(f) + g.T @ g / len(g) + alpha * np.eye(len(scale))
    rhs = f.T @ y.ravel() / len(f) + g.T @ u.ravel() / len(g)
    coef = np.linalg.solve(lhs, rhs) / scale
    return {"coef": coef.tolist()}


def predict(rgb, params):
    measured, inputs = channels(rgb)
    return measured + inputs @ params["coef"]
