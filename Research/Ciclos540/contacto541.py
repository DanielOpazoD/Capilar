"""Detector de la zona de contacto congelado antes del aprendizaje temporal."""

from functools import lru_cache
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from rutas544 import HERE


class Contact(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(9, 16, 5, 2, 2),
            nn.BatchNorm2d(16),
            nn.SiLU(),
            nn.Conv2d(16, 24, 3, padding=1),
            nn.BatchNorm2d(24),
            nn.SiLU(),
            nn.Conv2d(24, 32, 3, padding=2, dilation=2),
            nn.BatchNorm2d(32),
            nn.SiLU(),
            nn.Conv2d(32, 32, 3, padding=3, dilation=3),
            nn.BatchNorm2d(32),
            nn.SiLU(),
            nn.Conv2d(32, 16, 3, padding=1),
            nn.SiLU(),
            nn.Conv2d(16, 1, 1),
        )

    def forward(self, x):
        return self.net(x).flatten(1)


def gray(x):
    g = x[:, :18].reshape(len(x), 6, 3, 36, 36).float().mean(2)
    high = g - F.avg_pool2d(g, 7, 1, 3, count_include_pad=False)
    return torch.cat((high / 22, x[:, 18:].float() / 44), 1).clamp(-4, 4)


@lru_cache(None)
def model():
    m = Contact()
    with np.load(HERE / "Contacto541.npz") as z:
        m.load_state_dict({k: torch.from_numpy(z[k]) for k in z})
    return m.eval()


@torch.inference_mode()
def locate(x):
    p = model()(gray(torch.from_numpy(x[None])))[0].softmax(0).numpy().reshape(18, 18)
    v, u = np.unravel_index(p.argmax(), p.shape)
    y, x = np.indices(p.shape)
    d = (x - u) ** 2 + (y - v) ** 2
    core = p * (d <= 8)
    xx, yy = [1 + 6 * (core * a).sum() / core.sum() for a in (x, y)]
    return float(xx), float(yy), float(core.sum()), float(p[d > 16].sum())


def dataset(groups):
    from grupos544 import WORK, GROUPS

    xs = []
    targets = []
    for g in groups:
        for s in GROUPS[g]:
            with np.load(WORK / f"views/{s}.npz") as z:
                im = z["images"]
                steps = z["steps"]
            with np.load(WORK / f"masks/{s}.npz") as z:
                m = z["masks"]
                grid = z["steps"]
            for image, h in zip(im, steps):
                if not 9 <= h <= 30:
                    continue
                yy, xx = np.where(m[np.argmin(abs(grid - h))] == 0)
                targets.append(
                    [(a.mean() + 0.5) * 108 / m.shape[2] - 0.5 for a in (xx, yy)]
                )
                xs.append(image)
    return gray(torch.from_numpy(np.array(xs))), torch.tensor(
        targets, dtype=torch.float32
    )


def train():
    from grupos544 import TRAIN

    torch.manual_seed(541)
    torch.set_num_threads(3)
    x, t = dataset(TRAIN)
    a, b = dataset(["val"])
    xy = (
        torch.stack(
            torch.meshgrid(torch.arange(18), torch.arange(18), indexing="xy"), -1
        ).reshape(1, -1, 2)
        * 6
        + 1
    )
    m = Contact()
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    x, t, a, b, xy = (v.to(device) for v in (x, t, a, b, xy))
    m = m.to(device)
    opt = torch.optim.AdamW(m.parameters(), lr=0.003)
    best = 1000
    for step in range(701):
        m.train()
        ids = torch.randint(len(x), (48,))
        images = x[ids].clone()
        labels = t[ids].clone()
        images[:24] = images[:24].flip(3).clone()
        labels[:24, 0] = 107 - labels[:24, 0]
        images += torch.randn_like(images) * 0.045
        heat = (-((xy - labels[:, None]) ** 2).sum(2) / 40).softmax(1)
        loss = -(m(images).log_softmax(1) * heat).sum(1).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        if step % 50 == 0:
            m.eval()
            with torch.no_grad():
                pred = m(a)
                error = torch.norm(xy[0, pred.argmax(1)] - b, dim=1)
                score = float(error.clamp_max(30).mean())
                if score < best:
                    best = score
                    np.savez_compressed(
                        HERE / "Contacto541.npz",
                        **{
                            k: v.detach().cpu().numpy()
                            for k, v in m.state_dict().items()
                        },
                    )
                print(step, score, float((error < 11).float().mean()), flush=True)


if __name__ == "__main__":
    train()
