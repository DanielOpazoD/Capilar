"""Dos campos de desplazamiento tridimensional en coordenadas materiales, sin acceso a la curva de perfusión."""

import torch


@torch.no_grad()
def mechanics(shape, h, d):
    dev = shape.device
    n = len(shape)

    def draw(lo, hi):
        return lo + (hi - lo) * torch.rand(n, 1, 1, device=dev)

    y = (torch.arange(h, device=dev)[None, :, None] + 0.5) / d
    x = (torch.arange(d, device=dev)[None, None, :] + 0.5) / d - 0.5
    # Coordenadas nominales en diámetros, profundidad de indentación positiva hacia el interior.
    a = x - draw(-0.05, 0.05)
    b = y - shape[:, 0, None, None] + 0.05 - draw(-0.045, 0.045)
    radius = draw(0.225, 0.37)
    r2 = (a.square() + b.square()) / radius.square()
    center = torch.exp(-0.70 * r2)
    # La extensión tangencial termina de forma más gradual hacia la falange.
    taper = torch.exp(-((a / 0.34).square() + (b / 0.68).square()))
    gate = (1.0 - (x / 0.49).abs() ** 4).clamp(0.0, 1.0) * (y / 0.18).clamp(0.0, 1.0)
    magnitude = draw(0.042, 0.101) * center * gate
    quick = torch.stack((0.88 * a * magnitude, 0.88 * b * magnitude, magnitude), -1)
    theta = draw(0.0, 6.28318)
    shear = draw(0.012, 0.058) * taper * gate
    slow = torch.stack((shear * theta.cos(), shear * theta.sin(), 0.23 * shear), -1)
    # Pruebas de tensión, no tiempos biomecánicos medidos.
    tau = torch.cat((draw(0.065, 0.30), draw(0.38, 1.52)), 1).squeeze(2)

    # Control de orientación del mapa de superficie en el plano material.
    def minimum(f):
        u = f.diff(dim=2)[:, :-1] * d
        v = f.diff(dim=1)[:, :, :-1] * d
        det = (1.0 + u[..., 0]) * (1.0 + v[..., 1]) - u[..., 1] * v[..., 0]
        return det.amin((1, 2))

    low = torch.stack([minimum(q) for q in (quick, slow, quick + slow)], dim=1)
    assert low.min() > 0.40
    # Muestreo a media resolución del desplazamiento suave. Unidades en mm del modelo.
    m = torch.cat([quick, slow], dim=-1).permute(0, 3, 1, 2)
    m = torch.nn.functional.avg_pool2d(m, 2).permute(0, 2, 3, 1)
    return dict(modes=(m * 16.0).cpu().numpy().astype("f2"), tau=tau.cpu().numpy(), det=low.cpu().numpy())
