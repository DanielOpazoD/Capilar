"""Huella causal en coordenadas del tejido. Solo usa la captura pasiva Directa 570."""

import numpy as np
from observacion576 import PLANE, C

WIDTH = 32
X, Y = C.T
# El ajuste distingue el gradiente plano de una mancha central o alargada.
SURFACE = np.c_[np.ones(13), X, Y, X**2 + Y**2, X**2 - Y**2, 2 * X * Y]
FIT = np.linalg.pinv(SURFACE)
RING = np.arange(8)
# Proyección del anillo sobre su propia componente afín.
ANGLE = np.pi * RING / 4
CIRCLE = np.c_[np.ones(8), np.sin(ANGLE), -np.cos(ANGLE)]
PROJECT = CIRCLE @ np.linalg.pinv(CIRCLE)


def _smooth(a):
    # Ventana unilateral de 4 muestras. Nunca se promedia a través de la oclusión.
    c = np.cumsum(a, axis=0)
    c[4:] -= c[:-4].copy()
    return c / np.minimum(4, np.arange(1, len(a) + 1)).reshape(
        (-1,) + (1,) * (a.ndim - 1)
    )


def _field(a):
    return np.einsum("ij,tjk->tik", PLANE, a)


def _rms(x):
    return np.sqrt(np.mean(x * x, axis=1))


def huella(z, q, pos):
    """Devuelve 101 × 32. El reposo ocupa 20 muestras y el primer instante visible fija el eje."""
    z, q, pos = (np.asarray(a, dtype=float) for a in (z, q, pos))
    if z.shape != (121, 21, 3) or q.shape != (121, 21) or pos.shape != (121, 2):
        raise ValueError("Se esperaban 121 muestras en las 21 zonas de Directa 570")
    if not (np.isfinite(z).all() and np.isfinite(q).all()):
        raise ValueError("Faltan muestras de color o textura")
    # Limitar la influencia de testigos que cambian de forma incompatible
    # con sus vecinos. La anchura del recorte se fija antes de la compresión.
    a = np.concatenate((z, q[..., None]), axis=2)
    a -= np.median(a[:20], axis=0)
    ring = a[:, 13:]
    diffuse = np.einsum("ij,tjk->tik", PROJECT, ring)
    exc = ring - diffuse
    cap = np.maximum([0.018, 0.018, 0.025, 0.055], 2.5 * exc[:20].std(axis=(0, 1)))
    robust = diffuse + np.clip(exc, -cap, cap)
    relative = a[:, :13] - _field(robust)
    pre = relative[:20]
    v = _smooth(relative[20:])
    color = v[:, :, :3]
    texture = v[:, :, 3]
    mu = color.mean(1)
    axis = mu[0] / max(0.12, np.linalg.norm(mu[0]))
    amplitude = color @ axis
    ref = amplitude[0].mean().clip(0.15, 6.0)
    scale = amplitude.mean(1) / ref
    # Si el blanqueamiento solo se atenúa, el campo conserva su forma.
    # En tejido heterogéneo el retraso espacial puede crecer y volver a cero.
    change = color - scale[:, None, None] * color[0]
    spatial = change @ axis
    chroma = change - spatial[:, :, None] * axis
    modes = spatial @ FIT.T
    small = spatial - modes @ SURFACE.T
    # Una cinética ligeramente desplazada entre zonas admite un término
    # d(1-d), d = déficit medio estimado. Predecirlo usando solo el pasado.
    d = np.clip(scale, 0, 1)
    h = d * (1 - d)
    numer = np.cumsum(h[:, None] * spatial, axis=0)
    denom = np.cumsum(h * h)
    expected = np.zeros_like(spatial)
    expected[1:] = h[1:, None] * numer[:-1] / (0.012 + denom[:-1, None])
    innovation = spatial - expected
    # Un aporte luminoso aditivo puede reducir el contraste de textura.
    # La suma log G + log CV recupera la variación logarítmica de su amplitud.
    green = color[:, :, 2]
    tg = texture - texture.mean(1, keepdims=True)
    gg = green - green.mean(1, keepdims=True)
    corr = (tg * gg).mean(1) / np.sqrt(
        (np.mean(gg * gg, 1) + 0.0004) * (np.mean(tg * tg, 1) + 0.0009)
    )
    # Conservar giros y velocidad por separado. Un giroscopio ausente
    # queda señalado de forma explícita, sin imputar los cuadros perdidos.
    valid = np.isfinite(pos).all(1)
    if not valid[:20].all():
        valid[:] = False
    pose = np.where(valid[:, None], pos, 0.0)
    angle = (pose[20:] - pose[:20].mean(0)) * valid[20:, None]
    speed = np.linalg.norm(np.diff(angle, axis=0, prepend=angle[:1]), axis=1)
    # Discrepancia entre las dos referencias y dispersión residual en el anillo.
    rejected = _smooth(exc[20:])
    ring_shift = _smooth((ring[20:] - robust[20:]).mean(1))
    noise = max(0.004, np.std(pre[:, :, 0].mean(1)))
    # La derivada de la desviación cromática resalta una posible compensación
    # tardía de la iluminación, incluso si la luminosidad media parece continua.
    off = chroma.mean(1)
    slope = off - np.concatenate((np.repeat(off[:1], 5, axis=0), off[:-5]))
    out = np.column_stack(
        [
            mu,
            scale,  # 0:4 color y déficit
            6 * off,
            6 * slope,  # 4:10 cromaticidad residual
            3 * modes[:, 1:3],
            2 * modes[:, 3:],  # 10:15 pendiente y curvatura
            10 * _rms(small),
            6 * _rms(spatial),  # 15:17 textura espacial
            12 * _rms(innovation),
            6 * np.sqrt(np.mean(chroma**2, (1, 2))),
            3 * texture.mean(1),
            3 * _rms(tg),
            corr,  # 19:22 textura y luz
            (green + texture).mean(1),  # 22 señal difusa aproximada
            4 * _rms(rejected[:, :, :3]),
            5 * ring_shift[:, 0],  # 23:27 anillo
            2 * angle,
            5 * speed,
            valid[20:],  # 27:31 movimiento
            np.full(101, 10 * noise),  # 31 ruido previo
        ]
    )
    if out.shape != (101, WIDTH) or not np.isfinite(out).all():
        raise ValueError("Señal fuera de rango")
    return out.clip(-8, 8).astype(np.float32)
