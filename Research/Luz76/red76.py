"""Luz por región, gradientes del tejido y selección con énfasis en desacuerdos."""

import torch
from red73 import FAMILIES, VIEWS, K, dense, lag
from red75 import Cached
from red75 import Net as Clocks
from red75 import loss as previous
from torch import nn
from torch.nn import functional as F

__all__ = ["K", "FAMILIES", "VIEWS", "Net", "loss"]


class Net(Clocks):
    def __init__(self, index):
        super().__init__(index)
        # La referencia externa jamás lee el pulpejo, su eje ni sus auxiliares.
        self.references = nn.Sequential(dense(15, 24), nn.Linear(24, 3))
        self.optics = nn.Sequential(dense(23, 32), nn.Linear(32, 4))
        self.shape = nn.Sequential(dense(10, 16), nn.Linear(16, 8))
        self.discriminate = nn.Sequential(
            dense(24 * 6, 48), nn.Dropout(0.12), nn.Linear(48, 1)
        )
        self.register_buffer("center", (torch.arange(13) < 5).float().view(1, 1, -1, 1))

    def illumination(self, x):
        ring, shaft = x[..., 3:6], x[..., 6:9]
        c = torch.cat(
            [shaft, ring, ring - shaft, shaft - lag(shaft, 2), ring - lag(ring, 2)], -1
        )
        v = self.references((c / 9).clamp(-6, 6))
        # Dos estimaciones de la luz y confianza aprendida de la periferia.
        w = v[..., 2:3].sigmoid()
        return shaft[..., 1:2] + w * (ring[..., 1:2] - shaft[..., 1:2]) + 4 * v[
            ..., 0:1
        ], v

    def maps(self, x):
        ambient, ref = self.illumination(x)
        core, ring, shaft, plain, base = x[..., :15].chunk(5, -1)
        d = core - shaft
        z = torch.cat(
            [
                d / 12,
                (core - ring) / 10,
                (core - plain) / 4,
                (base - 128) / 65,
                (d - lag(d, 2)) / 6,
                ref,
                ambient / 10,
                x[..., 15:16],
                x[..., 16:17] / 6,
                x[..., 23:24],
                self.center.expand_as(ambient),
            ],
            -1,
        )
        opt = self.optics(z.clamp(-6, 6))
        nuisance = ambient + 6 * opt[..., 0:1]
        clean = core[..., 1:2] - nuisance
        # Estimar la señal sin sustituir todos los canales del sensor.
        corrected = x.clone()
        correction = (nuisance - shaft[..., 1:2]).clamp(-18, 18) * opt[
            ..., 1:2
        ].sigmoid()
        corrected[..., 1:2] = core[..., 1:2] - correction
        corrected[..., 10:11] = plain[..., 1:2] - correction
        return corrected, ambient, clean, opt[..., 2:4], ref[..., 1]

    def detailed(self, x):
        corrected, ambient, clean, extra, offset = self.maps(x)
        y, traj, local, score, logits = super().forward(corrected)
        # El clasificador ve los mapas, el contraste centro-borde y la persistencia.
        u = torch.cat([clean / 12, local[..., :2], extra], -1)
        q = self.shape(torch.cat([u, u - lag(u, 3)], -1).clamp(-6, 6))
        mid = q[:, :, :5].mean(2)
        border = q[:, :, 5:].mean(2)
        field = torch.cat([mid, mid - border, q.std(2, correction=0)], -1)
        spatial = self.discriminate(
            torch.cat(
                [
                    field[:, a:b].mean(1)
                    for a, b in (
                        (0, 4),
                        (4, 12),
                        (12, 20),
                        (20, 28),
                        (28, 34),
                        (34, 38),
                    )
                ],
                -1,
            )
        )
        v = clean[:, -4:, :, 0].mean(1)
        measures = torch.stack(
            [
                v[:, :5].mean(1),
                v[:, 5:].mean(1),
                v.std(1, correction=0),
                (ambient[:, -4:, :, 0] - x[:, -4:, :, 7]).mean((1, 2)),
                (clean[:, -4:, :, 0] - clean[:, -8:-4, :, 0]).mean((1, 2)),
            ],
            -1,
        )
        return (torch.cat([y, spatial, measures], 1), traj, local, score, logits), (
            ambient[..., 0],
            clean[..., 0],
            offset,
        )

    def forward(self, x):
        return self.detailed(x)[0]


def loss(net, x, label, truth, shift=None):
    (y, traj, local, score, logits), (ambient, clean, offset) = net.detailed(x)
    proxy = Cached(net, (y[:, :28], traj, local, score, logits))
    proxy.outside = net.outside
    base = previous(proxy, x, label, truth)
    valid, yes, time, _, _ = label.unbind(1)

    def avg(z, w=valid):
        return (z * w).sum() / w.sum().clamp_min(1.0)

    def hub(a, b, beta):
        return F.smooth_l1_loss(a, b, beta=beta, reduction="none")

    target = truth[..., 14:27]
    # Solo conocemos el verde canónico del tejido, no la irradiancia absoluta.
    # Se resta la intervención local del profesor de referencia.
    light = x[..., 1] - target
    if shift is not None:
        light = light - shift
    optics = avg(
        (
            hub(clean, target, 1.0) / (4 + target.abs())
            + 0.55 * hub(ambient, light, 2.0) / 8
            + 0.12 * hub(offset * 6, x[..., 4] - light, 2.0) / 8
        ).mean((1, 2))
    )
    a = y[:, 28]
    z = a.reshape(-1, 6)
    v = valid.reshape(-1, 6)
    delta = z[:, [0, 2]] - z[:, [1, 3]]
    paired = avg(F.softplus(0.65 - delta), v[:, [0, 2]] * v[:, [1, 3]])
    absolute = avg(F.binary_cross_entropy_with_logits(a, yes, reduction="none"))
    errors = (y[:, 9:13].detach() - time[:, None]).abs()
    unique = errors.lt(0.5).sum(1) == 1
    # No se cambian los relojes para convertir un desacuerdo en un ejemplo fácil.
    gate = y[:, 13:17].clamp_min(1e-7)
    top = -gate.gather(1, errors.argmin(1, keepdim=True)).squeeze(1).log()
    routing = avg(top, valid * yes * unique)
    return base + 0.58 * optics + 0.5 * absolute + 0.36 * paired + 0.24 * routing
