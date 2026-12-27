"""Separar señal central, iluminante y gradiente sobre una superficie material."""

from atlas80 import GRID
import numpy as np
from rutas276 import T
from reticula270 import raw

# Anillo y tres alturas en la falange. No son muestras de iluminación independientes del sensor.
REFERENCES = (slice(127, 135), slice(135, 140), slice(140, 145), slice(145, 150))
UV = GRID / 1.85
NX = UV[:, 0]
NY = np.minimum(0, UV[:, 1])
NZ = np.sqrt(1 - NX * NX - NY * NY)
NORMAL = np.stack([NX, NY, NZ], axis=1)
R2 = (UV**2).sum(1)


def channels(a):
    x = a[..., :3].astype("f")
    v = ((x > 3) & (x < 252)).all(-1)
    q = 0.10 + np.minimum(a[:, :1, :, 3].astype("f"), a[:, 1:, :, 3].astype("f")).clip(
        0, 1
    )
    support = q * v[:, :1] * v[:, 1:]
    z = np.log(x[:, 1:].clip(2) / x[:, :1].clip(2)).clip(-0.6, 0.6)
    return np.stack(
        [z[..., 1] - z[..., 0], z[..., 1] - z[..., 2], z[..., 0]], -1
    ), support


def estimate(z, w):
    w = w / w.sum(2, keepdims=True).clip(0.0001)
    return np.einsum("ntp,ntpc->ntc", w, z)


def illumination(z, w):
    color = []
    mass = []
    for region in REFERENCES:
        weight = w[:, :, region]
        color.append(estimate(z[:, :, region], weight))
        mass.append(weight.mean(2))
    return np.stack(color, 2), np.stack(mass, 2)


def project(z, w, curved):
    # Invertir el primer armónico de iluminación en el rojo. El cociente
    # tangencial/axial aproxima la dirección de incidencia efectiva.
    if curved:
        base = np.column_stack((np.ones(127), NORMAL[:, :2], NORMAL[:, 2] - 1)).astype(
            "f"
        )
        cen = z[..., 2] - estimate(z, w)[..., 2, None]
        lhs = (base.T * w[:, :, None, :]) @ base
        lhs += np.diag([0.01, 0.2, 0.2, 0.25]).astype("f")
        rhs = (w * cen) @ base
        coef = np.linalg.solve(lhs, rhs[..., None])[..., 0]
        incident = (coef[..., 1:] / 0.55).clip(-0.65, 0.65)
        incident[..., 2] += 1.0
        incident /= np.linalg.norm(incident, axis=-1, keepdims=True)
        cosine = (incident @ NORMAL.T).clip(0.15, 1)
        # Jacobiano de proyección y rechazo de modelos locales incompatibles.
        err = abs(cen - coef @ base.T)
        weight = w * (NZ / cosine).clip(0.55, 1.8) / (1 + (err / 0.055) ** 2)
    else:
        weight = w
    core = np.exp(-4 * R2)
    rim = np.exp(-12 * (np.sqrt(R2) - 0.72) ** 2)
    apex = estimate(z, weight * core)
    edge = estimate(z, weight * rim)
    return apex, edge, estimate(z, weight)


def compute(a):
    if a.shape[1:] != (39, 150, 4) or not np.isfinite(a).all():
        raise ValueError("Retícula inválida")
    z, w = channels(a)
    color, mass = illumination(z, w)
    z, w = z[:, :, :127], w[:, :, :127]
    flat = project(z, w, False)
    dome = project(z, w, True)
    return np.concatenate(
        [*flat, *dome, color.reshape(len(z), 38, 12), mass, w.mean(2, keepdims=True)], 2
    )


def field(a):
    return np.concatenate([compute(a[j : j + 96]) for j in range(0, len(a), 96)])


def reconstruct(f, curved=True, omit=None, only=None):
    # Volver a estimar al retirar por completo una zona de referencia.
    x = f[:, :, 9:18] if curved else f[:, :, :9]
    c = f[:, :, 18:30].reshape(len(f), 38, 4, 3)
    m = f[:, :, 30:34].copy()
    if omit is not None:
        m[:, :, omit] = 0
    if only is not None:
        m[:, :, [j for j in range(4) if j != only]] = 0
    mean = estimate(c, m)
    robust = m / (1 + np.square((c - mean[:, :, None]) / 0.04).sum(-1))
    ref = estimate(c, robust)
    spread = np.sqrt(estimate((c - ref[:, :, None]) ** 2, robust))
    tip, edge, skin = np.split(x, 3, axis=-1)
    corrected = skin - ref
    signal = tip - ref
    scale = np.hypot(0.025, signal[:, :3].mean(1, keepdims=True))
    return np.concatenate(
        [
            signal,
            corrected,
            edge - ref,
            tip - edge,
            signal / scale,
            corrected / scale,
            signal * spread,
            tip,
            ref,
            signal * ref,
            signal * f[:, :, 34:35],
            spread,
        ],
        2,
    )


if __name__ == "__main__":
    for name in ["train", "validation", "dev"]:
        f = field(raw(name))
        np.save(T / (name + "277.npy"), f)
        print(name, f.shape, flush=True)
