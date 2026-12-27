"""Contraste espacial y evidencia temporal de la persistencia de la huella."""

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
    measures.extend(
        (
            cross * 6,
            (ring[:, :, 0] - ring[:, :, 1]) * 4,
            green * g0 / g0.square().clamp_min(0.025),
            4 * (x[:, :, 77] - measures[2]),
            3 * (measures[0] - measures[4]),
            (rg + bg) * 2,
        )
    )
    return torch.stack(measures, 2).clamp(-5, 5)


def fingerprint(z, q, pos):
    """Evolución de la dirección cromática de cada parche frente al anillo.

    Estima un campo afín a partir de ocho testigos. Usa las primeras
    tres muestras tras la retirada para definir las direcciones ópticas.
    No usa las referencias del simulador ni otras tomas del lote.
    """
    from dominio596 import XY
    from exposicion623 import observe

    original = observe(z, q, pos)
    coords = torch.as_tensor(XY, dtype=z.dtype, device=z.device)
    ring = coords[13:]
    weights = (1 / 8) + (coords[:13] / ring.square().sum(0)) @ ring.T
    # Mantener la misma dirección de referencia a lo largo de la toma.
    v = z[:, 20:] - z[:, :20].mean(1, keepdim=True)
    patches = v[:, :, :13] - weights @ v[:, :, 13:]
    anchor = patches[:, :3].mean(1, keepdim=True)
    norm2 = anchor.square().sum(3).clamp_min(0.04)
    decay = (patches * anchor).sum(3) / norm2
    # Error perpendicular, sensible a una rotación cromática común y a
    # la pérdida local de la forma de la huella.
    perpendicular = patches - decay.unsqueeze(3) * anchor
    mean = decay.mean(2, keepdim=True)
    scatter = decay - mean
    residual = patches - mean.unsqueeze(3) * anchor
    direction = anchor / norm2.sqrt().unsqueeze(3)
    rotation = torch.linalg.cross(direction, patches)
    e = perpendicular.square().mean(2)

    def signal(x):
        return x.mean(2)

    def amplitude(x):
        return (x.square().mean(2) + 1e-7).sqrt()

    orth = signal(perpendicular)
    wide = torch.cat(
        (
            decay,
            scatter * 6,
            mean,
            (mean - 0.1) * 10,
            orth * 15,
            amplitude(perpendicular) * 12,
            signal(rotation) * 15,
            amplitude(rotation) * 12,
            amplitude(residual) * 10,
            (signal(perpendicular * direction)) * 18,
            orth / (e + 0.00005).sqrt(),
            signal(anchor.expand_as(patches)),
        ),
        2,
    )
    return torch.cat((original, wide.clamp(-6, 6)), 2)


WIDTH = 99 + 52


class Witness(Joint):
    def __init__(self):
        super().__init__()
        self.evidence = nn.Linear(64, 1)
        self.initial = nn.Sequential(nn.Linear(WIDTH + 17, 64), nn.SiLU())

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
        h = self.fuse(torch.cat((shared, joint.clamp(-5, 5)), 2))
        h = self.context(h.transpose(1, 2)).transpose(1, 2)
        logit = self.cls(self.summarize(h)).float()
        local = self.point(h).float()
        phase = (torch.logit((1 - axis).clamp(0.005, 0.995)) + local[:, :, 2]).sigmoid()
        density = local[:, :, 0] - 3 * (axis - 0.1).abs()
        time = (density.softmax(1) * (self.grid + 0.095 * local[:, :, 1].tanh())).sum(1)
        return logit, density, time, phase, factors, self.evidence(h).float().squeeze(2)
