"""Reconstrucción cromática por parche bajo luz constante a partir de una toma."""

import torch
from dominio596 import XY
from red638 import Witness, spectral
from red638 import fingerprint as original
from torch import nn

WIDTH = 151 + 12 + 3 * 12 + 6 + 39


def fingerprint(z, q, pos):
    """Cambios cromáticos en el marco del tejido a tres escalas de tiempo."""
    earlier = original(z, q, pos)
    v = z - z[:, :20].mean(1, keepdim=True)
    coords = torch.as_tensor(XY, device=z.device, dtype=z.dtype)
    ring = coords[13:]
    # Quitar el plano observado en los ocho testigos. El ángulo se fija al soltar.
    w = 1 / 8 + (coords[:13] / ring.square().sum(0)) @ ring.T
    tissue = v[:, :, :13] - w @ v[:, :, 13:]
    first = tissue[:, 20:23].mean(1, keepdim=True)
    norm = first.square().sum(3, keepdim=True).clamp_min(0.04).sqrt()
    axis = first / norm
    axial = (tissue * axis).sum(3, keepdim=True)
    rest = tissue - axial * axis
    # Una restricción particular de la luz en un solo punto no basta. Se
    # mide la deformación del campo y su diferencia con el ruido de reposo.
    y = torch.cat((tissue, rest), 3)
    p = y.mean(2)
    rms = (y.square().mean(2) + 1e-6).sqrt()
    compact = torch.cat((p, rms), 2)
    aux = []
    for gap in (1, 3, 8):
        d = compact[:, gap:] - compact[:, :-gap]
        base = (d[:, : 20 - gap].square().mean(1, keepdim=True) + 0.000009).sqrt()
        pre = d[:, 20 - gap :]
        post = torch.cat((d[:, 20:], d[:, -1:].expand(-1, gap, -1)), 1)
        aux.append((post - pre) / base)
    dif = p[:, 20:] - p[:, 20:23].mean(1, keepdim=True)
    return torch.cat(
        (
            earlier,
            (compact[:, 20:] * 5).clamp(-6, 6),
            torch.cat(aux, 2).clamp(-6, 6),
            dif.clamp(-4, 4),
            tissue[:, 20:].flatten(2).clamp(-4, 4),
        ),
        2,
    )


class Single(Witness):
    def __init__(self):
        super().__init__()
        self.initial = nn.Sequential(nn.Linear(WIDTH + 17, 64), nn.SiLU())
        self.fixed = nn.Linear(64, 39)
        self.link = nn.Linear(9, 8)
        self.evidence = nn.Linear(64, 6)

    def forward(self, x):
        if x.shape[1:] != (101, WIDTH):
            raise ValueError("Dimensiones inválidas")
        extra_light = spectral(x)
        axis = 0.48 * x[:, :, 77] + 0.52 * extra_light[:, :, 2]
        center = x[:, :, 96]
        extra = torch.stack(
            (
                self.grid.expand(len(x), -1) / 10,
                12 * (axis - 0.1),
                4 * (axis - 0.25),
                8 * (axis - 0.1).abs(),
                center - x[:, :, 0],
            ),
            2,
        ).clamp(-5, 5)
        encoded = self.initial(torch.cat((x, extra, extra_light), 2))
        h = self.encoder(encoded.transpose(1, 2)).transpose(1, 2)
        pooled = self.pool(self.summarize(h))
        shared = torch.cat((h, pooled[:, None].expand(-1, 101, -1)), 2)
        out = self.source(shared).float()
        # Tres cabezas libres. El error de cierre es observable incluso sin referencia.
        tissue = x[:, :, 0] + 0.4 * out[:, :, 0]
        light = center - x[:, :, 0] + 0.4 * out[:, :, 1]
        camera = 0.2 * out[:, :, 2]
        error = tissue + light + camera - center
        base = tissue[:, :1]
        residual = tissue * base / (base.square() + 0.008)
        factors = torch.stack((tissue, light, camera), 2)
        joint = torch.stack(
            (
                residual,
                10 * (residual - 0.1),
                camera * 8,
                light * 3,
                tissue * 2,
                (residual - axis) * 8,
                error * 10,
                out[:, :, 3],
            ),
            2,
        )
        # Campo tridimensional de color, en las coordenadas fijas del
        # tejido. Separar variación regional del cambio común a las zonas.
        patch = x[:, :, -39:].reshape(len(x), 101, 13, 3)
        correction = self.fixed(h).float().reshape_as(patch)
        fixed = patch + 0.45 * correction
        mu = fixed.mean(2)
        start = fixed[:, :3].mean(1, keepdim=True)
        project = (fixed * start).sum(3) / (start.square().sum(3) + 0.004)
        rotation = (fixed - project.unsqueeze(3) * start).square().mean(2)
        relative = project.mean(2, keepdim=True)
        evidence = torch.cat(
            (
                mu,
                (rotation + 1e-7).sqrt(),
                relative,
                project.std(2, unbiased=False, keepdim=True),
                (relative - residual.unsqueeze(2)) * 8,
            ),
            2,
        )
        joint = joint + self.link(evidence.clamp(-5, 5)).float()
        h = self.fuse(torch.cat((shared, joint.clamp(-5, 5)), 2))
        h = self.context(h.transpose(1, 2)).transpose(1, 2)
        logit = self.cls(self.summarize(h)).float()
        local = self.point(h).float()
        phase = (torch.logit((1 - axis).clamp(0.005, 0.995)) + local[:, :, 2]).sigmoid()
        density = local[:, :, 0] - 3 * (axis - 0.1).abs()
        time = (density.softmax(1) * (self.grid + 0.095 * local[:, :, 1].tanh())).sum(1)
        return logit, density, time, phase, factors, self.evidence(h).float(), fixed
