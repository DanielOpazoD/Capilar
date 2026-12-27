"""Reloj retrospectivo. Sin acceso al simulador, otras tomas o el criterio de 612R."""

import torch
from torch import nn

from geometria614 import WIDTH


class Block(nn.Module):
    def __init__(self, dilation):
        super().__init__()
        self.temporal = nn.Sequential(
            nn.GroupNorm(8, 64),
            nn.Conv1d(64, 64, 5, padding=2 * dilation, dilation=dilation),
            nn.SiLU(),
            nn.Conv1d(64, 64, 1),
        )

    def forward(self, x):
        return x + self.temporal(x)


class Clock(nn.Module):
    """Apoyo al evento separado de cuándo ocurriría, condicionado al cruce."""

    def __init__(self, spatial=True):
        super().__init__()
        mask = torch.ones(WIDTH)
        if not spatial:
            # Media, color, testigos globales y tiempo, sin orientación ni gradientes.
            mask[4:24] = 0
            mask[28:44] = 0
            mask[48:68] = 0
            mask[72:77] = 0
            mask[80:] = 0
        self.register_buffer("mask", mask, persistent=False)
        self.register_buffer(
            "grid", torch.arange(101, dtype=torch.float32) / 10, persistent=False
        )
        self.encode = nn.Sequential(nn.Linear(WIDTH + 4, 64), nn.SiLU())
        self.core = nn.Sequential(*[Block(d) for d in (1, 2, 5, 11, 21)])
        self.fc = nn.Sequential(
            nn.Linear(64 * 11, 128),
            nn.SiLU(),
            nn.Dropout(0.1),
            nn.Linear(128, 64),
            nn.SiLU(),
        )
        self.classifier = nn.Linear(64, 4)
        self.local = nn.Sequential(nn.Linear(128, 64), nn.SiLU(), nn.Linear(64, 4))

    def forward(self, x):
        if x.shape[1:] != (101, WIDTH):
            raise ValueError("Señal temporal incompatible")
        b = len(x)
        axis = x[:, :, 77]
        # Enfoque local y contexto global del nivel residual, incluso cerca del final.
        y = torch.stack(
            (
                self.grid.expand(b, -1) / 10,
                (axis - 0.10) * 12,
                (axis - 0.25) * 4,
                (axis - 0.1).abs() * 8,
            ),
            2,
        )
        encoded = self.encode(torch.cat((x * self.mask, y.clamp(-4, 4)), 2))
        h = self.core(encoded.transpose(1, 2)).transpose(1, 2)
        bins = h[:, 1:].reshape(b, 10, 10, 64).mean(2)
        context = self.fc(torch.cat((h[:, 0], bins.flatten(1)), 1))
        logit = self.classifier(context)
        pulse = self.local(
            torch.cat((h, context[:, None].expand(-1, 101, -1)), 2)
        ).float()
        # Densidad en intervalos de 100 ms más una corrección menor que un intervalo.
        density = pulse[:, :, 0] - 3.0 * (axis - 0.1).abs()
        weights = density.softmax(dim=1)
        dt = (weights * (self.grid + 0.095 * torch.tanh(pulse[:, :, 1]))).sum(1)
        # Dos observables distintos. Fase normalizada y amplitud de R/G bajo luz fija.
        phase = (
            torch.logit((1.0 - axis).clamp(0.005, 0.995)) + pulse[:, :, 2]
        ).sigmoid()
        color = x[:, :, 0] + pulse[:, :, 3] * 0.35
        return logit.float(), density, dt, phase, color
