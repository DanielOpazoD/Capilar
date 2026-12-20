"""Relojes propuestos en cada prefijo y contraste físico auxiliar."""

import numpy as np
from selector82 import sigmoid

END = 0.625 + np.arange(38) * 0.25
OPT = [3, 4, 5, 9, 10, 11]


def curves(out):
    logits = out[..., :5]
    margin = logits[..., 1] - np.logaddexp.reduce(logits[..., [0, 2, 3, 4]], axis=-1)
    recent = sigmoid(margin)
    phase = sigmoid(out[..., 8])
    date = END - out[..., 5]
    rival = logits[:, 6:]
    probs = np.exp(rival - np.logaddexp.reduce(rival, axis=-1, keepdims=True))
    hazard = probs[..., 3:].sum(-1)
    deficit = out[..., 6][:, OPT]
    uncertainty = out[..., 7][:, OPT]
    return recent, phase, date, hazard, deficit, uncertainty


def seq(out):
    recent, phase, date, halt, d, u = curves(out)
    # Todas las operaciones agregan redes de la misma ventana, nunca fechas futuras.
    a = recent.mean(1)
    b = phase.mean(1)
    r = halt.mean(1)
    delta = b - np.column_stack([np.zeros(len(b)), b[:, :-1]])
    e = (0.10 - d.mean(1)) / (0.025 + u.mean(1) + d.std(1))
    uncertainty = recent.std(1) + phase.std(1) + halt.std(1)
    votes = np.stack(
        [
            a + 0.6 * b - r - 0.65 * uncertainty,
            a + 0.55 * b - r - 0.4 * uncertainty + 0.16 * e.clip(-2, 2),
            a + 0.35 * delta + 0.42 * b - r - 0.65 * uncertainty,
            recent[:, 9:].mean(1) + 0.45 * b - r - 0.45 * uncertainty,
        ],
        -1,
    )
    ok = (a > 0.30) & (b > 0.50) & (END >= 1.375) & (r < 0.22)
    return np.where(ok[..., None], votes, -10.0), date.mean(1)


def linear(x):
    # Aproximación sRGB. La ganancia por canal se estima fuera del centro.
    rgb = x[..., :3].astype("f") / 255
    rgb = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    ratio = (0.01 + rgb[:, 1:, 13:]) / (0.01 + rgb[:, :1, 13:])
    gain = 0.30 * ratio[:, :, :1] + 0.70 * ratio[:, :, 1:]
    recovered = (rgb[:, :1, :13] + 0.01) * gain - 0.01
    residual = rgb[:, 1:, :13] - recovered
    # Proyectar fuera de la dirección acromática y permitir un componente especular aditivo.
    direction = gain / np.linalg.norm(gain, axis=-1, keepdims=True)
    neutral = (residual * direction).sum(-1, keepdims=True)
    chrom = residual - neutral * direction
    init = chrom[:, :3].mean(1, keepdims=True)
    contrast = (init**2).sum((2, 3))
    proportion = (init * chrom).sum((2, 3)) / (contrast + 0.0006)
    glint = neutral.mean((2, 3))
    return np.column_stack(
        [
            contrast,
            proportion[:, ::4],
            proportion[:, -4:].mean(1),
            proportion[:, -6:].std(1),
            glint.max(1),
            glint.std(1),
            np.std(glint[:, 1:] - glint[:, :-1], 1),
            np.mean(abs(ratio[:, :, 0] - ratio[:, :, 1]), (1, 2)),
            x[:, 1:, :13, 3].mean((1, 2), dtype="f"),
        ]
    )


def weighted(a, b, t):
    w = (a**2) * (b + 0.04)
    p = w / (1e-9 + w.sum(1, keepdims=True))
    m = (p * t).sum(1)
    k = w.argmax(1)
    spread = np.sqrt((p * (t - m[:, None]) ** 2).sum(1))
    return np.column_stack(
        [
            a.max(1),
            m,
            t[np.arange(len(t)), k],
            spread,
            b[:, -1],
            b.max(1),
            b[:, -5:].mean(1),
            np.diff(b, axis=1).max(1),
            p.max(1),
            a.sum(1),
        ]
    )


def features(x, v, out):
    recent, phase, date, halt, d, u = curves(out)
    a, b, t = [z.mean(1) for z in (recent, phase, date)]
    c = weighted(a, b, t)
    parts = [
        weighted(*(z[:, i : i + 3].mean(1) for z in (recent, phase, date)))
        for i in range(0, 12, 3)
    ]
    alt = np.stack([p[:, 1] for p in parts], 1)
    others = []
    for layer in [d, u, halt, phase, recent]:
        y = layer.mean(1)
        others.extend(
            [
                y[:, 0],
                y[:, -1],
                y[:, -4:].mean(1),
                y.min(1),
                y.max(1),
                y.std(1),
                layer.std(1).mean(1),
                layer.std(1)[:, -1],
            ]
        )
    f = np.column_stack(
        [
            c,
            *parts,
            *others,
            alt.std(1),
            abs(v[:, 0] - c[:, 1]),
            abs(v[:, 2] - c[:, 2]),
            linear(x),
            v,
        ]
    )
    assert np.isfinite(f).all()
    return f, c
