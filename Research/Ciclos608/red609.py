"""Descomposición retrospectiva de la huella observada en Directa 570.

Las coordenadas se mantienen en el orden de observacion576. Una muestra
es una sola toma. Las redes y las normalizaciones no mezclan tomas.
"""

import torch
from torch import nn


class _Temporal(nn.Module):
    def __init__(self, dilation):
        super().__init__()
        self.block = nn.Sequential(
            nn.GroupNorm(8, 64),
            nn.Conv1d(64, 64, 5, padding=2 * dilation, dilation=dilation),
            nn.SiLU(),
            nn.Conv1d(64, 64, 1),
        )

    def forward(self, x):
        return x + self.block(x)


class Restorer(nn.Module):
    """Reconstruye contrastes logarítmicos (R/G, B/G, G) × 22 frente al reposo.

    z [B,121,21,3], q [B,121,21], pos [B,121,2] y, opcionalmente,
    mask [B,121,21] con True para parches observables. Las primeras 20
    muestras son de reposo y las 101 restantes comienzan en la retirada.
    El lector debe rechazar una toma sin soporte antes de interpretar la
    estimación. Las zonas ocultas se reconstruyen, no se observan.
    """

    def __init__(self):
        super().__init__()
        core = [
            (x, y) for y in range(-2, 3) for x in range(-2, 3) if x * x + y * y <= 4
        ]
        ring = [
            (0, -162),
            (115, -115),
            (162, 0),
            (115, 115),
            (0, 162),
            (-115, 115),
            (-162, 0),
            (-115, -115),
        ]
        xy = torch.tensor(core, dtype=torch.float32) / 3
        uv = torch.tensor(ring, dtype=torch.float32) / 162
        self.register_buffer("xy", xy, persistent=False)
        self.register_buffer("slope", xy @ torch.linalg.pinv(uv), persistent=False)
        self.register_buffer(
            "t", torch.linspace(0, 1, 101)[None, :, None], persistent=False
        )
        self.encode = nn.Sequential(nn.Linear(56, 64), nn.SiLU())
        self.temporal = nn.Sequential(*(_Temporal(d) for d in (1, 4, 12, 25)))
        # Diez ventanas de un segundo más la observación inicial. El orden
        # temporal de las pausas importa aunque el promedio sea el mismo.
        self.summary = nn.Sequential(
            nn.Linear(64 * 11, 128),
            nn.SiLU(),
            nn.Dropout(0.08),
            nn.Linear(128, 64),
            nn.SiLU(),
        )
        self.read = nn.Linear(64, 4)
        self.phase = nn.Sequential(nn.Linear(128, 48), nn.SiLU(), nn.Linear(48, 3))
        self.shape = nn.Sequential(nn.Linear(82, 48), nn.SiLU(), nn.Linear(48, 10))

    def _observe(self, z, q, pos, mask):
        a = torch.cat((z, q.unsqueeze(-1)), dim=-1)
        ok = torch.isfinite(a).all(-1)
        if mask is not None:
            ok = ok & mask.bool()
        w = ok.unsqueeze(-1).to(a.dtype)
        # El valor oculto nunca participa en el centrado ni en las derivadas.
        a = torch.where(ok.unsqueeze(-1), a, 0.0).clamp(-32, 32)
        count = w[:, :20].sum(1, keepdim=True)
        a = a - a[:, :20].sum(1, keepdim=True) / count.clamp_min(1.0)
        w = w * (count > 0)
        wc, wr = w[:, :, :13], w[:, :, 13:]
        nc = wc.sum(2, keepdim=True).clamp_min(1.0)
        nr = wr.sum(2, keepdim=True).clamp_min(1.0)
        ring = a[:, :, 13:]
        mu = (wr * ring).sum(2, keepdim=True) / nr
        centered = wr * (ring - mu)
        # Proyección del plano exterior a las 13 coordenadas fijas.
        field = mu + (self.slope @ centered) * (8 / nr)
        x = wc * (a[:, :, :13] - field)
        avg = x.sum(2, keepdim=True) / nc
        dev = x - wc * avg
        s = (dev.square().sum(2) / nc.squeeze(2) + 1e-6).sqrt()
        rs = (centered.square().sum(2) / nr.squeeze(2) + 1e-6).sqrt()
        m = avg.squeeze(2)
        # Separar la ausencia de giroscopio de un teléfono inmóvil.
        seen = torch.isfinite(pos).all(-1, keepdim=True)
        base = seen[:, :20].sum(1, keepdim=True)
        p = torch.where(seen, pos, 0.0).clamp(-32, 32)
        p = (p - p[:, :20].sum(1, keepdim=True) / base.clamp_min(1)) * seen * (base > 0)
        return x, m, s, mu.squeeze(2), rs, dev, p, seen, w

    def forward(self, z, q, pos, mask=None):
        if (
            z.shape[1:] != (121, 21, 3)
            or q.shape != z.shape[:-1]
            or pos.shape != (len(z), 121, 2)
            or (mask is not None and mask.shape != q.shape)
        ):
            raise ValueError("Se esperaban 121 instantes, 21 zonas y dos ángulos")
        x, m, s, ring, rs, dev, p, seen, w = self._observe(z, q, pos, mask)
        b = len(z)
        post = m[:, 20:]
        pose = p[:, 20:]
        initial = post[:, :1, :3]
        proj = (post[:, :, :3] * initial).sum(-1, True) / initial.square().sum(
            -1, True
        ).clamp_min(0.025)
        r = proj.clamp(-1, 2)
        off = post[:, :, :3] - initial * r
        diff = post - torch.cat((post[:, :1], post[:, :-1]), 1)
        drift = pose - torch.cat((pose[:, :1], pose[:, :-1]), 1)
        # Gradientes horizontal y vertical. No se filtra a través de la oclusión.
        grad = (self.xy.T @ dev[:, 20:]).flatten(2)
        pre = m[:, :20].square().mean(1, True).add(1e-6).sqrt()
        seq = torch.cat(
            (
                post,
                s[:, 20:] * 5,
                ring[:, 20:],
                rs[:, 20:] * 4,
                grad,  # 24
                pose * 3,
                drift * 7,
                seen[:, 20:].to(z.dtype),  # 29
                post[:, :1].expand(-1, 101, -1),
                pre.expand(-1, 101, -1) * 8,  # 37
                r,
                off * 10,
                diff * 8,  # 45
                w[:, 20:, :13].mean(2),
                w[:, 20:, 13:].mean(2),  # 47
                self.t.expand(b, -1, -1),  # 48
                (s[:, 20:] - s[:, 20:21]) * 5,
                (rs[:, 20:] - rs[:, 20:21]) * 5,  # 56
            ),
            -1,
        )
        y = self.temporal(self.encode(seq.clamp(-6, 6)).transpose(1, 2)).transpose(1, 2)
        windows = y[:, 1:].reshape(b, 10, 10, 64).mean(2)
        context = self.summary(torch.cat((y[:, 0], windows.flatten(1)), 1))
        read = self.read(context)
        # Reloj inicial por duración acumulada del contraste pendiente, con
        # corrección aprendida. La cola puede volver a cambiar de sentido.
        prior = ((r[:, :90, 0] - 0.1) * 32).sigmoid().sum(1)
        dt = 9 * torch.sigmoid(read[:, 3] + torch.logit((prior + 2) / 94))
        logits = read[:, :3]
        phase = self.phase(torch.cat((y, context[:, None].expand(-1, 101, -1)), -1))
        path = (
            torch.logit((1.0 - r[:, :, 0]).clamp(0.025, 0.975)) + phase[:, :, 0]
        ).sigmoid()
        # Cada zona conserva su firma cromática y puede recuperarse a distinta
        # velocidad. Dos componentes residuales permiten cambios de tonalidad
        # fuera de la hipótesis de atenuación pura.
        observation = x[:, 20:]
        local = torch.cat(
            (
                observation[:, 0],
                observation.mean(1),
                (observation - r.unsqueeze(-1) * observation[:, :1]).mean(1) * 5,
                x[:, :20].square().mean(1).add(1e-6).sqrt() * 5,
                self.xy.expand(b, -1, -1),
            ),
            -1,
        )
        params = self.shape(
            torch.cat((local.clamp(-6, 6), context[:, None].expand(-1, 13, -1)), -1)
        )
        signature = observation[:, 0, :, :3] + params[:, :, :3] * 0.35
        lag = 0.85 * params[:, :, 3].tanh()
        state = (1 - path[:, :, None]) * (1 - lag[:, None] * path[:, :, None])
        mix = phase[:, :, 1:] @ params[:, :, 4:].reshape(b, 13, 2, 3).transpose(
            1, 2
        ).flatten(2)
        signal = signature[:, None] * state.unsqueeze(-1) + 0.05 * mix.reshape(
            b, 101, 13, 3
        )
        clean = signal * logits[:, 1].sigmoid()[:, None, None, None]
        return clean, path, logits, dt
