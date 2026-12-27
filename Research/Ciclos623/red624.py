"""Estimar las tres contribuciones del contraste y su evolución a partir de una toma."""

import torch
from red615 import Block
from torch import nn


class Joint(nn.Module):
    def __init__(self):
        super().__init__()
        self.register_buffer(
            "grid", torch.arange(101, dtype=torch.float32) / 10, persistent=False
        )
        self.initial = nn.Sequential(nn.Linear(104, 64), nn.SiLU())
        self.encoder = nn.Sequential(*[Block(d) for d in (1, 3, 8, 18)])
        self.pool = nn.Sequential(
            nn.Linear(64 * 11, 96),
            nn.SiLU(),
            nn.Dropout(0.1),
            nn.Linear(96, 48),
            nn.SiLU(),
        )
        self.source = nn.Sequential(nn.Linear(112, 48), nn.SiLU(), nn.Linear(48, 4))
        self.fuse = nn.Sequential(nn.Linear(120, 64), nn.SiLU())
        self.context = nn.Sequential(Block(2), Block(9))
        self.point = nn.Linear(64, 3)
        self.cls = nn.Sequential(
            nn.Linear(64 * 11, 96), nn.SiLU(), nn.Dropout(0.1), nn.Linear(96, 5)
        )

    @staticmethod
    def summarize(h):
        return torch.cat(
            (h[:, 0], h[:, 1:].reshape(len(h), 10, 10, 64).mean(2).flatten(1)), 1
        )

    def forward(self, x):
        if x.shape[1:] != (101, 99):
            raise ValueError("Dimensiones inválidas")
        axis = x[:, :, 77]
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
        encoded = self.initial(torch.cat((x, extra), 2))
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
