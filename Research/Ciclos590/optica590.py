"""Estimadores pasivos en la grilla de Directa 570 y auxiliar contrafactual aislado."""

import numpy as np
from observacion576 import PLANE, C, R

XY = np.vstack([C, R])
# Aproximación elipsoidal. La profundidad y la luz incidente no son metadatos.
axes = XY * np.array([0.8, 0.54])
normal = np.column_stack([axes, np.sqrt(1 - (axes**2).sum(1))])
design = np.column_stack([np.ones(21), normal])
fit = np.linalg.pinv(design)
# Componente de curvatura que no se explica por una superficie plana.
depth = normal[:13, 2] - PLANE @ normal[13:, 2]
depth /= np.linalg.norm(depth)


def relative(z, plane=PLANE):
    x = z - np.median(z[:14], axis=0)
    return x, x[:, : len(plane)] - np.einsum("ij,tjk->tik", plane, x[:, len(plane) :])


def observe(z, q, position, cross=None, *, partial=False):
    if z.shape != (121, 21, 3) or q.shape != (121, 21) or position.shape != (121, 2):
        raise ValueError("Dimensiones de captura")
    plane, curvature, grid, surface, pseudo = PLANE, depth, C, normal, fit
    count = 13
    if not np.isfinite(z).all() or not np.isfinite(q).all():
        if not partial:
            raise ValueError("Color o textura sin soporte")
        keep = np.isfinite(z).all((0, 2)) & np.isfinite(q).all(0)
        center = keep[:13]
        count = int(center.sum())
        grid = C[center]
        if (
            not keep[13:].all()
            or not keep[6]
            or count < 10
            or ((grid > 0).sum(0) < 2).any()
            or ((grid < 0).sum(0) < 2).any()
            or not np.isnan(z[:, ~keep]).all()
            or not np.isnan(q[:, ~keep]).all()
            or cross is not None
        ):
            raise ValueError("El soporte espacial previo no se conserva")
        # Mismos índices en los 121 instantes. Nunca se rellenan los ausentes.
        grid = (grid - grid.mean(0)) * 13 / count
        plane = PLANE[center]
        curvature = depth[center] * 13 / count
        surface = normal[keep]
        pseudo = np.linalg.pinv(design[keep])
        z = z[:, keep]
        q = q[:, keep]
    raw, u = relative(z, plane)
    a = raw[:, :count].mean(1)
    b = raw[:, count:].mean(1)
    w = u.mean(1)
    tex = q - np.median(q[:14], axis=0)
    tex = tex[:, :count] - tex[:, count:] @ plane.T
    # Dos contrastes y un componente común de log RGB. Escala de captura 22.
    # Diferencia rojo-azul y curvatura logarítmica del canal verde.
    spectrum = np.c_[
        w[:, 0] - w[:, 1], w[:, 0] + w[:, 1], w[:, 2] + (w[:, 0] + w[:, 1]) / 3
    ]
    has = np.isfinite(position).all()
    angle = position - position[:14].mean(0) if has else np.zeros_like(position)
    # Ajustar la iluminación del reposo en las normales y rotarlas con el teléfono.
    light = pseudo @ (z[:14].mean(0)[:, 2] - np.median(z[:10, :, 2], 0))
    light[3] += 6.0  # Hipótesis frontal débil para una cámara que registra diferencias.
    turns = np.deg2rad(angle)
    tilt = (
        np.cross(np.c_[turns, np.zeros(len(turns))][:, None, :], surface[None])
        @ light[1:]
    )
    tilt = tilt[:, :count] - tilt[:, count:] @ plane.T
    brightness = u[:, :, 2] + (u[:, :, 0] + u[:, :, 1]) / 3 - tilt
    # Regresión individual con textura, intensidad residual y movimiento.
    # Ningún coeficiente se ajusta sobre la recuperación.
    predictors = np.stack(
        [brightness, tex, *[np.broadcast_to(v[:, None], tex.shape) for v in angle.T]],
        -1,
    )
    mat = predictors[:14].reshape(-1, 4)
    beta = np.linalg.solve(
        mat.T @ mat + 0.035 * np.eye(4), mat.T @ u[:14, :, 0].ravel()
    )
    correction = predictors @ beta

    def rms(x):
        return np.sqrt(np.mean(x[14:20] ** 2))

    noise = rms(u[:, :, 0])
    residue = rms(u[:, :, 0] - correction)
    trust = np.clip(1 - residue / (noise + 1e-8), 0, 1)
    # Rehuir extrapolaciones si la pose/sombra supera la excitación de reposo.
    lim = 3 * correction[:14].std() + 0.002
    fixed = u[:, :, 0] - trust * correction.clip(-lim, lim)
    # Trayectoria del brillo y relieve. Son indicios, no un mapa de profundidad medido.
    g = brightness @ grid / 3
    geometry = np.c_[
        fixed.mean(1),
        brightness @ curvature,
        g,
        tex.mean(1),
        tex.std(1),
        np.full(121, noise),
        np.full(121, trust if has else -1),
    ]
    visible = np.c_[
        a, raw[:, :count, 0].std(1), b, w[:, 0], spectrum, u[:, :, 0].std(1), geometry
    ]
    assert visible.shape == (121, 20)
    # Las cuatro últimas componentes no existen en capturas. Se cortan antes
    # de normalizar o calcular la inferencia pasiva.
    extra = np.zeros((121, 4))
    if cross is not None:
        _, pol = relative(cross)
        extra[:, :3] = pol.mean(1)
        extra[:, 3] = pol[:, :, 0].std(1)
    return np.round(np.c_[visible, extra][20:].clip(-10, 10).astype("f"), 4)
