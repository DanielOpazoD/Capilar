"""Dinámica óptica local causal sobre siete por siete vecindades de la huella."""

import torch
from torch.nn import functional as F


def lag(x, n=1):
    return torch.cat([x[:, :1].expand(-1, n, *x.shape[2:]), x[:, :-n]], 1)


def derivatives(c, quality):
    """El campo normal aparente tiene unidades de celdas/s. No es flujo de sangre."""
    s = (c + lag(c) + lag(c, 2)) / 3
    dt = 2 / 15
    v = (s - lag(s, 2)) / dt
    a = (v - lag(v, 2)) / dt
    ok = torch.minimum(quality, lag(quality, 2))

    def grad(axis):
        ii = torch.arange(7, device=c.device)
        lo = (ii - 1).clamp_min(0)
        hi = (ii + 1).clamp_max(6)
        u = s.index_select(axis, hi) - s.index_select(axis, lo)
        den = (hi - lo).view(1, 1, 7, 1) if axis == 2 else (hi - lo).view(1, 1, 1, 7)
        return (
            u
            / den
            * torch.minimum(ok.index_select(axis, hi), ok.index_select(axis, lo))
        )

    gy, gx = grad(2), grad(3)
    alpha = -v / (gx.square() + gy.square() + 0.04)
    return (
        torch.stack(
            [v * 0.18, a * 0.025, gx, gy, alpha * gx * 0.12, alpha * gy * 0.12], -1
        )
        * ok[..., None]
    )


def features(x, arm, mix=None):
    # Permutar las curvas antes de calcular vecinos. Ninguna semilla de identidad en las variables.
    n, t = x.shape[:2]
    local = x[:, :, :441].view(n, t, 49, 9)
    aux = x[:, :, 441:]
    if arm == 0:
        local = local.mean(2, keepdim=True).expand_as(local)
    if arm == 1:
        if mix is None:
            raise ValueError("Falta permutación")
        local = local.gather(2, mix[:, None, :, None].expand_as(local))
    z = local.reshape(n, t, 7, 7, 9)
    b, g, r, qb, qg, qr, contact, bleach, w = z.unbind(-1)
    # Normalización por masa de la celda. B/G siguen disponibles con R recortado.
    red = qr / w.clamp_min(0.10)
    value = (r - red * g - (1 - red) * 0.5 * (b + g)) / w.clamp_min(0.15)
    reliability = torch.minimum(qb, qg)
    motion = (
        derivatives(value, reliability) if arm in [1, 3] else z.new_zeros(n, t, 7, 7, 6)
    )
    # La rama de promedios y la espacial tienen idéntica capacidad y número de pesos.
    field = torch.cat([z, value[..., None] * reliability[..., None], motion], -1)
    common = field.mean((2, 3))
    v = common - lag(common, 3)
    return (
        torch.cat([field.flatten(2), common, v, aux], -1).clamp(-5, 5) * aux[:, :, -1:]
    )
