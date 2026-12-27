"""Luz, existencia de cruce y fecha condicional, siempre para una sola toma."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from luz295 import describe, guard
from train300 import Net, apply_field, fields

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[1] / "build/ciclos300"
AXIS = 0.5 + 0.25 * np.arange(38)


@lru_cache(None)
def model(i):
    net = Net(i // 2)
    with np.load(ROOT / f"nube/pesos/color{i}.npz", allow_pickle=False) as f:
        net.load_state_dict({k: torch.tensor(f[k]) for k in f.files})
    return net.eval()


def corr(x, y):
    a = x - x.mean(1, keepdims=True)
    b = y - y.mean(1, keepdims=True)
    return np.mean(a * b, 1) / np.sqrt(np.mean(a * a, 1) * np.mean(b * b, 1) + 1.0e-10)


def spatial(corrected, delta, curve):
    ref, p = fields(corrected)
    skin = p[..., :3] - ref[:, :, 1:2, :3]
    # Medir la proyección del cambio RGB en la dirección inicial de cada zona.
    rgb = skin.numpy().astype(float)
    chroma = rgb - rgb.mean(-1, keepdims=True)
    base = chroma[:, :3].mean(1)
    energy = (base**2).sum(-1)
    trace = (chroma * base[:, None]).sum(-1)
    amp = np.sqrt(energy.mean(1))
    projection = trace.sum(2) / energy.sum(1, keepdims=True).clip(0.025)
    residual = projection - curve
    red = (delta[..., 0] - delta[..., 1]).numpy()
    light = red[:, :, 2:7].mean(2)
    local = light - red[:, :, 1]
    gain = trace[:, :3].mean(1) - trace[:, -5:].mean(1)
    return {
        "amplitude": amp,
        "regions": ((gain > 0.01) & (gain > 0.35 * energy)).sum(1),
        "residual": np.median(residual[:, -6:], axis=1),
        "spread": np.std(residual[:, -10:], axis=1),
        "correlation": corr(residual[:, 1:], residual[:, :-1]),
        "correction": np.ptp(light, axis=1),
        "local": np.ptp(local, axis=1),
        "coupling": corr(local, curve),
    }


@torch.inference_mode()
def signals(x):
    x = torch.as_tensor(x, dtype=torch.float32)
    parts = [model(i)(x) for i in range(8)]
    shift = torch.stack([parts[i][2] for i in (2, 3, 6, 7)]).mean(0)
    fixed = apply_field(x, -shift)
    p = torch.stack([out[0].sigmoid() for out in parts[:4]], 1).numpy().astype(float)
    curves = torch.stack([out[1] for out in parts[:4]], 1).numpy().astype(float)
    curve = curves.mean(1)
    q = torch.stack([out[0] for out in parts[4:]], 1).numpy().astype(float)
    medians = q[:, :, 1]
    date = np.median(medians, axis=1)
    half = np.mean(q[:, :, 2] - q[:, :, 0], axis=1) * 0.5
    cross = np.where(curve > 0.1, AXIS[None], 0).max(1) + 0.125
    return dict(
        prob=p.mean(1),
        floor=p.min(1),
        baseP=p[:, :2].mean(1),
        fixedP=p[:, 2:].mean(1),
        gapP=p.std(1),
        tail=curve[:, -5:].mean(1),
        tailSD=curves[:, :, -5:].mean(2).std(1),
        slope=curve[:, -4:].mean(1) - curve[:, -8:-4].mean(1),
        cross=cross,
        date=date,
        sd=medians.std(1),
        width=half,
        lo=q[:, :, 0].mean(1),
        hi=q[:, :, 2].mean(1),
        baseT=medians[:, :2].mean(1),
        fixedT=medians[:, 2:].mean(1),
        **spatial(fixed, shift, curve),
    )


def evidence(x, raw):
    if x.shape != (len(x), 38, 92) or raw.shape != (len(x), 39, 150, 4):
        raise ValueError("Perfil o registro incompleto")
    if not np.isfinite(x).all() or not np.isfinite(raw).all():
        raise ValueError("Observación no finita")
    torch.set_num_threads(1)
    # Los testigos y las redes se evalúan antes de consultar las decisiones de 244.
    witness = describe(raw)
    level, noise, z, turn, valid = np.moveaxis(witness, 2, 0)
    blocks = [signals(x[i : i + 96]) for i in range(0, len(x), 96)]
    ev = {k: np.concatenate([d[k] for d in blocks]) for k in blocks[0]}
    shaft = level[:, 1:]
    ev.update(
        drift=guard(witness),
        halo=level[:, 0],
        shaft=np.median(shaft, 1),
        turn=(turn[:, 1:] * valid[:, 1:]).sum(1),
        z=np.median(z[:, 1:], 1),
        quality=valid[:, 1:].sum(1),
        noise=np.median(noise[:, 1:], 1),
    )
    if not all(np.isfinite(v).all() for v in ev.values()):
        raise ValueError("Reconstrucción no finita")
    return ev


def development():
    import pickle

    from reticula264 import raw
    from rutas282 import T

    with (T / "dev.pkl").open("rb") as f:
        m, _, _, _, _, hands = pickle.load(f)
    return m["a"], hands, raw("dev")


if __name__ == "__main__":
    a, h, raw = development()
    ev = evidence(a["profile"], raw)
    np.savez(CACHE / "dev.npz", **ev)
    print("Perfiles", len(h), "manos", len(np.unique(h)))
