"""Descomposición temporal con varias proyecciones de luz en el plano cromático."""
import torch
from red624 import Joint
from torch import nn


def spectral(x):
    """Tres proyecciones con distinta pendiente, independientes para cada toma.

    x[...,0:3] son las diferencias centro-periferia. Si la deriva de R/G
    se opone a B/G en proporción s, la combinación s*R/G+B/G la anula
    en unidades logarítmicas. No se conoce s y los tres ejes pueden fallar.
    """
    rg, bg, green = x[:, :, :3].unbind(2)
    measures = []
    for slope in (0.55, 1.28, 2.5):
        mix = (slope * rg + bg) / (slope + 1)
        anchor = mix[:, :1]
        relative = mix * anchor / anchor.square().clamp_min(0.015)
        measures.extend((relative, 6 * (relative - 0.10)))
    rg0, bg0 = rg[:, :1], bg[:, :1]
    cross = (bg * rg0 - rg * bg0) / (rg0.square() + bg0.square() + 0.01).sqrt()
    ring = x[:, :, 24:26] / 3
    g0 = green[:, :1]
    measures.extend((
        cross * 6, (ring[:, :, 0] - ring[:, :, 1]) * 4,
        green * g0 / g0.square().clamp_min(0.025),
        4 * (x[:, :, 77] - measures[2]),
        3 * (measures[0] - measures[4]), (rg + bg) * 2,
    ))
    return torch.stack(measures, 2).clamp(-5, 5)


class Spectrum(Joint):
    def __init__(self):
        super().__init__()
        self.initial = nn.Sequential(nn.Linear(116, 64), nn.SiLU())

    def forward(self, x):
        if x.shape[1:] != (101, 99):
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
        h = self.fuse(torch.cat((shared, joint.clamp(-5, 5)), 2))
        h = self.context(h.transpose(1, 2)).transpose(1, 2)
        logit = self.cls(self.summarize(h)).float()
        local = self.point(h).float()
        phase = (torch.logit((1 - axis).clamp(0.005, 0.995)) + local[:, :, 2]).sigmoid()
        density = local[:, :, 0] - 3 * (axis - 0.1).abs()
        time = (density.softmax(1) * (self.grid + 0.095 * local[:, :, 1].tanh())).sum(1)
        return logit, density, time, phase, factors
