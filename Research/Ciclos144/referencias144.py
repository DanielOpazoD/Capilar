"""Resumen de luz computable desde los parches, sin etiquetas ni reloj previo."""

import numpy as np


def optics(x):
    a = x[:, :, 178:192].reshape(len(x), 38, 2, 7).astype("f")
    light = a[:, :, :, :3]
    chroma = light - light.mean(3, keepdims=True)
    mad = np.maximum(0, a[:, :, :, 3:6]).mean(3)
    q = a[:, :, :, 6].clip(0, 1)
    change = np.abs(np.diff(light, axis=1, prepend=light[:, :1])).mean(3)
    # Cada serie mantiene su propia varianza, calidad y velocidad.
    penalty = (mad + change + 0.15 * (1 - q)).transpose(0, 2, 1)
    dispute = np.abs(chroma[:, :, 0] - chroma[:, :, 1]).mean(2)
    step = np.abs(light[:, :, 0] - light[:, :, 1]).mean(2)
    tissue = x[:, :, 192:].reshape(len(x), 38, 13, 4)
    y = tissue[:, :, :, :3]
    center = y[:, :, :5].mean(2)
    edge = y[:, :, 5:].mean(2)
    contrast = center - edge
    spread = np.abs(y - y.mean(2, keepdims=True)).mean((2, 3))
    speed = np.diff(y, axis=1)
    motion = np.abs(speed - speed.mean(2, keepdims=True)).mean((2, 3))
    signal = np.column_stack(
        [
            x[:, 0, 172:175],
            q.mean(1),
            mad.mean(1),
            change.mean(1),
            dispute.mean(1),
            step.mean(1),
            dispute[:, -4:].mean(1),
            spread.mean(1),
            motion.mean(1),
            motion.max(1),
            motion[:, -6:].mean(1),
            contrast[:, :3].mean(1),
            contrast[:, -3:].mean(1),
            np.abs(contrast).mean((1, 2)),
            tissue[:, :, :, 3].mean((1, 2)),
            np.abs(np.diff(contrast, axis=1)).mean((1, 2)),
        ]
    )
    return dict(penalty=penalty, dispute=dispute, step=step, signal=signal)


def reliability(z, o):
    # Peso por canal de reconstrucción. Más desacuerdo entre referencias
    # favorece al testigo sin referencia externa. Nunca escalar por el T90.
    sigma = z["sigma"].astype(float).clip(0.01, 0.18)
    drift = o["dispute"] + 0.25 * o["step"]
    penalty = o["penalty"]
    extra = np.stack(
        [
            penalty[:, 0] + drift,
            penalty[:, 1] + drift,
            np.full_like(drift, 0.22),
            0.5 * (penalty.mean(1) + drift),
        ],
        1,
    )
    precision = 1 / (0.022**2 + sigma**2)
    w = precision / (1 + 3 * extra.clip(0, 2))
    return w / w.sum(1, keepdims=True)


def merge(z, o):
    w = reliability(z, o)
    d = z["level"].astype(float)
    value = (w * d).sum(1)
    spread = np.sqrt((w * (d - value[:, None]) ** 2).sum(1))
    # El error común no se divide por el número de votos.
    uncertainty = (w * z["sigma"]).sum(1) + spread
    return value, uncertainty, w


def historic():
    from bancos144 import PAST, source, folder

    out = []
    for k in PAST:
        path = folder(k) / "optics.npz"
        if not path.exists():
            path.parent.mkdir(exist_ok=True, parents=True)
            np.savez(path, **optics(np.load(source(k) / "x.npy")))
        with np.load(path) as f:
            out.append(dict(f))
    return {k: np.concatenate([r[k] for r in out]) for k in out[0]}


if __name__ == "__main__":
    print(historic()["signal"].shape)
