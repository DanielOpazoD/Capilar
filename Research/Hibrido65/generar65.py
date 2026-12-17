"""Generador diferenciable de albedo anclado a tejido. Solo requiere torch y numpy fuera del Mac."""

import json, time, os, hashlib
from pathlib import Path
import numpy as np
import torch
from fisica_gpu import mechanics
from torch import nn
from torch.nn import functional as F

LEVELS = [0.10, 0.25, 0.50, 0.75, 0.90]


def descriptor(g):
    """Estadísticos en una banda verde de 60 x 24. No se transfieren píxeles."""
    features = []
    for patch in (g[:, 10:23, 6:18], g[:, 28:47, 6:18]):
        # Atenuar la intensidad absoluta, conservando gradientes y estructura espacial.
        p = patch / patch.mean((1, 2), keepdim=True).clamp_min(0.08)
        y = torch.linspace(-1, 1, p.size(1), device=g.device)[None, :, None]
        x = torch.linspace(-1, 1, p.size(2), device=g.device)[None, None, :]
        p = p - p.mean((1, 2), keepdim=True)
        for a in (x, y):
            p = p - a * (a * p).mean((1, 2), keepdim=True) / a.square().mean()
        for signal in (
            p,
            p.diff(dim=1),
            p.diff(dim=2),
            p.diff(n=2, dim=1),
            p.diff(n=2, dim=2),
            p.mean(2),
            p.mean(1),
        ):
            features.append(signal.reshape(len(g), -1).square().mean(-1).add(1.0e-7).sqrt())
    v = g[:, 21:52, 6:18]
    contrast = (torch.minimum(v[:, 4:], v[:, :-4]) - v[:, 2:-2]) / v[:, 2:-2].clamp_min(0.08)
    # Envolvente transversal robusta, independiente del detector del Mac.
    features.append(contrast.mean(-1).amax(1).clamp_min(0.001))
    return torch.stack(features, dim=-1) * 100


class Material(nn.Module):
    """Una distribución por réplica. Los parámetros actúan antes de la iluminación y el códec."""

    def __init__(self, summary, rep):
        super().__init__()
        assert summary["subjects"] == 30 and summary["version"] == 65
        self.rep = rep
        self.register_buffer(
            "proportions",
            torch.tensor([summary[k] for k in ("cap", "fold", "width")], dtype=torch.float32),
        )
        self.register_buffer("levels", torch.tensor(LEVELS))
        self.register_buffer("target", torch.tensor(summary["descriptor"], dtype=torch.float32))
        self.style = nn.Sequential(
            nn.Linear(12, 48), nn.SiLU(), nn.Linear(48, 48), nn.SiLU(), nn.Linear(48, 9)
        )
        self.register_buffer(
            "bias", torch.tensor([-0.5, -0.35, -0.6, -0.3, -0.5, 0.0, -0.35, -0.75, -0.8])
        )

    def empirical(self, p):
        # Interpolación por intervalos y extrapolación corta solo en los extremos.
        j = torch.searchsorted(self.levels, p.contiguous()).clamp(1, 4)

        def take(a):
            return self.proportions.gather(1, a.T).T

        a = (p - self.levels[j - 1]) / (self.levels[j] - self.levels[j - 1])
        return torch.lerp(take(j - 1), take(j), a)

    def forward(self, b, d=48, export=False):
        dev = self.target.device

        def u(n=1):
            return torch.rand((b, n), device=dev)

        z = torch.randn((b, 12), device=dev)
        par = torch.sigmoid(self.style(z) + self.bias)
        params = par[:, :, None, None]
        coarse, fine, lines, alpha, minor, spread, scatter, banding, bend = params.unbind(1)
        proportions = self.empirical(u(3))
        cap = proportions[:, 0].clamp(0.43, 0.91)
        pos = proportions[:, 1].clamp(1.16, 1.95)
        width = proportions[:, 2].clamp(0.038, 0.13)

        def col(x):
            return x.reshape(-1, 1, 1)

        h = round(d * (3.35 if export else 2.5))
        x = ((torch.arange(d, device=dev) + 0.5) / d - 0.5)[None, None, :]
        y = ((torch.arange(h, device=dev) + 0.5) / d)[None, :, None]

        def field(ky, kx):
            noise = torch.randn((b, 1, round(ky * h / d), kx), device=dev)
            return F.interpolate(noise, size=(h, d), mode="bicubic", align_corners=False)[:, 0]

        large = field(16, 10)
        small = field((34, 41, 32)[self.rep], (30, 30, 39)[self.rep])
        anis = field(36, 6)
        phi = col(u()) * 6.283
        radius = (
            (x + 0.14 * col(z[:, 2])).square() + (0.74 * y - 0.47 + 0.08 * col(z[:, 5])).square() + 0.001
        ).sqrt()
        ridge = torch.sin(
            radius * (164.0 + col(u()) * 76.0) + 0.6 * large + phi + 1.3 * torch.sin(12 * x + phi)
        )
        grain = (
            (0.012 + 0.118 * coarse) * large
            + (0.016 + 0.152 * fine) * small
            + (0.01 + 0.054 * lines) * ridge
            + 0.072 * banding * anis
        )
        slope = col(u() - 0.5) * 0.38
        curve = col(u() - 0.5) * 0.74
        ys = (
            col(pos)
            + slope * x
            + curve * x.square()
            + 0.009 * torch.sin(10 * x + phi)
            - 0.009 * phi.sin()
        )
        amp = (0.075 + 0.345 * alpha) * (0.72 + 0.28 * col(u())) * torch.where(col(u()) < 0.12, 0.33, 1.0)
        sigma = col(width) * (0.23 + 0.38 * spread)
        primary = torch.exp(-((y - ys) / sigma).square())
        gap = 0.042 + 0.061 * col(u())
        twin = (
            (col(u()) < 0.54)
            * (0.14 + 0.6 * minor)
            * torch.exp(-((y - ys - gap) / (0.72 * sigma)).square())
        )
        second = col(pos) + 0.77 + 0.38 * col(u()) - 0.5 * slope * x - 0.4 * curve * x * x
        relief = (primary + twin + 0.68 * torch.exp(-((y - second) / (0.8 * sigma)).square())) * (
            0.87 + 0.13 * torch.cos(x * 8 + phi)
        )
        folds = amp * relief
        # Corrección difusa suave de la caída lateral. El brillo especular no recibe esta corrección.
        shoulder = (1.0 - (2 * x).square()).clamp(0.01, 1.0).sqrt()
        rolloff = (0.36 + 0.64 * (0.86 * shoulder - 0.346 * 2 * x).clamp_min(0.0)).clamp_min(0.42)
        gain = (0.91 / rolloff) ** (0.10 + 0.9 * scatter)
        albedo = ((1.0 + grain.clamp(-0.30, 0.30)) * (1.0 - folds.clamp_max(0.58)) * gain).clamp(
            0.32, 1.78
        )
        if export:
            # Relieve local y coordenadas materiales de los dos modos de retroceso.
            elevation = (0.0025 * large + 0.001 * small - (0.006 + 0.015 * bend) * relief).clamp(
                -0.035, 0.012
            )
            return albedo, elevation, torch.stack((cap, pos, width), 1), par
        # Cámara auxiliar de ajuste. El examen usa la cámara completa de Capilar, fuera de esta pérdida.
        image = (albedo * rolloff).clamp_min(0.1) ** (0.43 + 0.10 * col(u()))
        image = image[:, None]
        soft = F.avg_pool2d(image, 3, 1, 1, count_include_pad=False)
        image = torch.lerp(image, soft, 0.16 + 0.77 * u().view(b, 1, 1, 1))
        img = F.avg_pool2d(image, 2)[:, 0]
        img = img + torch.randn_like(img) * col(u()) * 0.007
        a = descriptor(img)
        order = a.sort(0).values
        quant = order[(self.levels * (b - 1)).round().long()]
        dist = (torch.log(quant + 0.15) - torch.log(self.target + 0.15)).square()
        loss = dist.mean() + 0.25 * dist[:, -1].mean() + 0.002 * (par - 0.5).square().mean()
        return loss, quant


def train(summary, rep, device, steps=2850, batch=96):
    torch.manual_seed(65407 + rep)
    net = Material(summary, rep).to(device)
    opt = torch.optim.AdamW(net.parameters(), lr=0.005, weight_decay=0.003)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps, eta_min=0.0003)
    log = []
    for i in range(steps):
        opt.zero_grad(set_to_none=True)
        loss, q = net(batch)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 2.0)
        opt.step()
        sched.step()
        if i in (0, steps // 4, steps // 2, steps - 1):
            log.append(dict(step=i + 1, loss=loss.item(), median=q[2].detach().cpu().tolist()))
    assert all(torch.isfinite(v).all() for v in net.parameters())
    return net.eval(), log


@torch.no_grad()
def atlas(net, n=120, d=96):
    torch.manual_seed(65300 + net.rep)
    # Cada índice corresponde a una mano y a uno de sus tres posibles dedos.
    m, z, shape, latent = net(n, d=d, export=True)
    return dict(
        albedo=m.cpu().numpy().astype("f2"),
        relief=z.cpu().numpy().astype("f2"),
        shape=shape.cpu().numpy(),
        latent=latent.cpu().numpy(),
        **mechanics(shape, m.shape[1], d),
    )


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    from google.cloud import storage

    start = time.monotonic()
    assert torch.cuda.is_available()
    dev = "cuda"
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("highest")
    k = int(os.environ["CLOUD_RUN_TASK_INDEX"])
    assert k in range(3)
    root = Path(__file__).parent
    source = root / "estadisticas.json"
    s = json.loads(source.read_text())
    n, b = 2850, 96
    net, history = train(s, k, dev, n, b)
    data = atlas(net)
    for key, val in net.state_dict().items():
        data["net_" + key] = val.detach().cpu().numpy()
    dest = Path("/tmp") / f"atlas{k}.npz"
    np.savez_compressed(dest, **data)
    card = dict(
        steps=n,
        batch=b,
        index=k,
        examples=n * b,
        maps=len(data["shape"]),
        parameters=sum(v.numel() for v in net.parameters()),
        gpu=torch.cuda.get_device_name(0),
        cuda=torch.version.cuda,
        torch=str(torch.__version__),
        history=history,
        sha256=sha(dest),
        input=sha(source),
        program=sha(Path(__file__)),
        physics=sha(root / "fisica_gpu.py"),
        seconds=time.monotonic() - start,
    )
    log = dest.with_suffix(".json")
    log.write_text(json.dumps(card, allow_nan=False))
    store = storage.Client(project=os.environ["PILOTO_PROYECTO"]).bucket(os.environ["PILOTO_SALIDA"])
    for p in (dest, log):
        store.blob("resultado/" + p.name).upload_from_filename(str(p), if_generation_match=0, timeout=120)


if __name__ == "__main__":
    main()
