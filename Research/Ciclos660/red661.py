"""Dos especialistas temporales. Cada fila procede de una sola captura."""

import torch
from dominio596 import XY
from red615 import Block
from red638 import fingerprint as original
from torch import nn

WIDTH = 151 + 36


def fingerprint(z, q, pos):
    """Separar el cambio común, el gradiente y la curvatura de la huella."""
    earlier = original(z, q, pos)
    xy = torch.as_tensor(XY, dtype=z.dtype, device=z.device)
    ring = xy[13:]
    w = 1 / 8 + (xy[:13] / ring.square().sum(0)) @ ring.T
    v = z - z[:, :20].mean(1, keepdim=True)
    core = v[:, :, :13] - w @ v[:, :, 13:]
    axis = core[:, 20:23].mean(1, keepdim=True)
    unit = axis / (axis.square().sum(3, keepdim=True) + 0.01).sqrt()
    orth = core - (core * unit).sum(3, keepdim=True) * unit
    # Proyecciones sobre el centro y las dos pendientes. El último
    # contraste recoge la diferencia entre el núcleo y el borde del parche.
    radial = xy[:13].square().sum(1)
    basis = torch.stack(
        (torch.ones_like(radial) / 13, *xy[:13].T / 3, radial - radial.mean())
    )
    spatial = (basis @ torch.cat((core, orth), 3)).flatten(2)
    compact = torch.cat((core.mean(2), orth.mean(2)), 2)
    noise = (compact[:, :20].square().mean(1, keepdim=True) + 0.00005).sqrt()
    post = compact[:, 20:]
    delta = post[:, 4:] - post[:, :-4]
    padded = torch.cat((torch.zeros_like(post[:, :4]), delta), 1)
    return torch.cat(
        (
            earlier,
            (spatial[:, 20:] * 6).clamp(-6, 6),
            (padded / noise).clamp(-6, 6),
            (post / noise).clamp(-8, 8),
        ),
        2,
    )


class Specialist(nn.Module):
    def __init__(self, optical):
        super().__init__()
        self.optical = optical
        self.register_buffer(
            "grid", torch.arange(101, dtype=torch.float32) / 10, persistent=False
        )
        self.project = nn.Sequential(nn.Linear(WIDTH, 64), nn.SiLU())
        self.temporal = nn.Sequential(*[Block(i) for i in (1, 2, 5, 10, 18)])
        self.summary = nn.Sequential(
            nn.Linear(11 * 64, 96),
            nn.SiLU(),
            nn.Dropout(0.1),
            nn.Linear(96, 48),
            nn.SiLU(),
        )
        self.cls = nn.Linear(48, 5 if optical else 4)
        if not optical:
            self.competing = nn.Sequential(
                nn.Linear(112, 48), nn.SiLU(), nn.Linear(48, 5)
            )

    def forward(self, x):
        if x.ndim != 3 or x.shape[1:] != (101, WIDTH):
            raise ValueError("Entrada incompatible")
        h = self.temporal(self.project(x).transpose(1, 2)).transpose(1, 2)
        summary = self.summary(
            torch.cat(
                (h[:, 0], h[:, 1:].reshape(len(h), 10, 10, 64).mean(2).flatten(1)), 1
            )
        )
        logits = self.cls(summary).float()
        if self.optical:
            return logits
        scores = self.competing(
            torch.cat((h, summary[:, None].expand(-1, 101, -1)), 2)
        ).float()
        apparent = 1 - (0.6 * x[:, :, 77] + 0.4 * x[:, :, 125]).clamp(0.003, 0.997)
        # La rama de llegada predice la evolución sin interrupción. La
        # rama de detención estima cuánto faltaría en el escenario parcial.
        level = (torch.logit(apparent) + scores[:, :, 0]).sigmoid()
        partial = level * (1 - 0.39 * scores[:, :, 1].sigmoid())
        divergence = scores[:, :, 2]
        density = scores[:, :, 3] - 4 * (level - 0.90).abs()
        t = (density.softmax(1) * (self.grid + 0.09 * scores[:, :, 4].tanh())).sum(1)
        return logits, level, partial, divergence, density, t
