"""Geometría aparente de una sola toma de Directa 570.

Se proyectan tanto el campo central como los testigos sobre los mismos modos
angulares. El giro se observa mediante sus efectos en el color, la textura
y los ángulos de cámara. No se infiere profundidad ni una normal 3D métrica.
Solo se usa la toma visible, sin perfiles, etiquetas ni parámetros de cámara.
"""

import torch

WIDTH = 96


def _modes():
    """Once contrastes espaciales fijos, con simetría de cuarto de vuelta."""
    core = [
        (x / 3, y / 3) for y in range(-2, 3) for x in range(-2, 3) if x * x + y * y <= 4
    ]
    e = 115 / 162
    ring = [(0, -1), (e, -e), (1, 0), (e, e), (0, 1), (-e, e), (-1, 0), (-e, -e)]

    def coefficients(xy):
        x, y = zip(*xy)
        xx = [u * u - v * v for u, v in xy]
        yx = [2 * u * v for u, v in xy]

        def row(a):
            norm = sum(u * u for u in a)
            return [u / norm for u in a]

        return [[1 / len(xy)] * len(xy), row(x), row(y), row(xx), row(yx)]

    c, r = coefficients(core), coefficients(ring)
    rho = [x * x + y * y for x, y in core]
    radial = [d - sum(rho) / 13 for d in rho]
    scale = sum(abs(d) for d in radial) / 2
    # El anillo solo tiene un radio, de modo que no determina la curvatura radial.
    out = [a + [-v for v in b] for a, b in zip(c, r)]
    out.append([d / scale for d in radial] + [0.0] * 8)
    out.extend([0.0] * 13 + a for a in r)
    return torch.tensor(out, dtype=torch.float32)


_MODES = _modes()


def describe(z, q, pos):
    """21 zonas, 3 contrastes y textura durante 20+101 instantes a 10 Hz.

    Devuelve B × 101 × WIDTH. El cálculo de cada toma es retrospectivo. Las
    diferencias temporales jamás atraviesan la fase de oclusión. La validación
    de calidad y el rechazo de señales incompletas corresponden al lector.
    """
    if (
        z.ndim != 4
        or z.shape[1:] != (121, 21, 3)
        or q.shape != z.shape[:-1]
        or pos.shape != (z.shape[0], 121, 2)
    ):
        raise ValueError("Se requieren 121 muestras de 21 zonas y dos ángulos")
    # La resta entre centro y periferia puede ser mucho menor que cada término.
    # Mantener precisión en esa proyección incluso bajo autocast del entrenador.
    with torch.autocast(device_type=z.device.type, enabled=False):
        return _describe(z.float(), q.float(), pos.float())


def _describe(z, q, pos):
    b = len(z)
    a = torch.cat((z, q.unsqueeze(-1)), dim=-1)
    a = torch.where(torch.isfinite(a), a, 0.0).clamp(-32.0, 32.0)
    # Una única proyección para todos los instantes y las cuatro componentes.
    moments = _MODES.to(z.device) @ a
    modes = moments[:, 20:] - moments[:, :20].mean(1, keepdim=True)
    center = modes[:, :, 0, :]
    signature = center[:, :1, :3]
    energy = signature.square().sum(2, keepdim=True)
    d = (
        (center[:, :, :3] * signature).sum(2, keepdim=True) / energy.clamp_min(0.025)
    ).clamp(-1, 2)
    # Si toda la huella pierde amplitud sin cambiar de forma, estos residuos se anulan.
    residual = modes[:, :, :6, :] - d[..., None] * modes[:, :1, :6, :]
    # Una recuperación heterogénea admite cambio de forma proporcional a d(1-d).
    # Aprenderlo con la fase de mayor contraste, extrapolar al resto de la curva
    # y retener el error. Incluye los modos de media, inclinación y radio.
    amp = d.clamp(0, 1)
    design = amp * (1 - amp)
    weight = design * (amp > 0.4)
    spatial = torch.cat(
        (residual[:, :, :3, :3], residual[:, :, 5:6, :3]), dim=2
    ).reshape(b, 101, 12)
    fit = (weight * spatial).sum(1, True) / (weight * design).sum(1, True).clamp_min(
        0.04
    )
    innovation = spatial - design * fit
    # Ángulo de cámara, con bandera de disponibilidad y sin saltos en huecos.
    seen = torch.isfinite(pos).all(-1, True)
    prior = seen[:, :20].sum(1, True)
    p = torch.where(seen, pos, 0.0).clamp(-32.0, 32.0)
    available = seen[:, 20:] & (prior > 0)
    pose = (p[:, 20:] - p[:, :20].sum(1, True) / prior.clamp_min(1)) * available

    def prev(x):
        return torch.cat((x[:, :1], x[:, :-1]), 1)

    turn = (pose - prev(pose)) * (available & prev(available))
    # Cambio de dirección en el plano. Producto y área orientada de los
    # gradientes de verde y textura en el anillo, relacionados con el centro.
    green = modes[:, :, 7:9, 2]
    texture = modes[:, :, 7:9, 3]
    shift = modes[:, :, 1:3, 2]

    def alignment(x, y):
        return torch.stack(
            ((x * y).sum(2), x[:, :, 0] * y[:, :, 1] - x[:, :, 1] * y[:, :, 0]), 2
        )

    alignment_features = torch.cat(
        (alignment(green, texture), alignment(green, shift)), 2
    )
    # Derivadas retrospectivas de ancho 0,4 s, unilaterales en los extremos.
    before = torch.cat((d[:, :1].expand(-1, 4, -1), d[:, :-4]), 1)
    after = torch.cat((d[:, 4:], d[:, -1:].expand(-1, 4, -1)), 1)
    return torch.cat(
        (
            center,
            modes[:, :, 1:6].flatten(2) * 3,
            modes[:, :, 6:].flatten(2) * 3,  # 44
            residual.flatten(2) * 6,  # 68
            (center - prev(center)) * 8,  # 72
            pose * 3,
            turn * 12,
            available.float(),  # 77
            d,
            (after - before) * 3,
            (after + before - 2 * d) * 6,  # 80
            alignment_features * 25,  # 84
            innovation * 12,  # 96
        ),
        2,
    ).clamp(-8, 8)
