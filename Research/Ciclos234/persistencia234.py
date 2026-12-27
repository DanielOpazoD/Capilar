"""Comparar ventanas completas después de la fecha propuesta. Registro y propuesta retrospectivos."""

import numpy as np

AXIS = 0.5 + 0.25 * np.arange(38)
END = AXIS + 0.125
DELAYS = np.array([0.25, 0.5, 1.0])


def diff(x):
    return np.diff(x, axis=1, prepend=x[:, :1])


def level(x):
    return x[..., 1] - x[..., 0]


def spatial(x):
    """La huella radial se estima antes del contraste proximal, en unidades de 4 log RGB."""
    skin = x[:, :, 14:66].reshape(len(x), 38, 13, 4)
    refs = x[:, :, :14].reshape(len(x), 38, 2, 7)
    g = x[:, :, 66:].reshape(len(x), 38, 13, 2)
    center = np.median(skin[:, :, :5, :3], axis=2)
    outer = np.median(skin[:, :, 5:, :3], axis=2)
    other = refs[..., :3]
    ch = level(other)
    # Referencias con poca textura, contaminación cromática radial o inestabilidad local
    # se contraen hacia cero. No se presupone que la falange sea fondo constante.
    pattern = level(center) - level(outer)
    quality = refs[..., 6].clip(0, 1)
    variation = np.sqrt(np.mean(refs[..., 3:6] ** 2, -1))
    excess = (ch - ch[:, :, ::-1]) * np.sign(pattern[:, :, None])
    bleed = np.maximum(excess - 0.03, 0) / (abs(pattern[:, :, None]) + 0.12)
    jump = np.abs(diff(ch) - diff(ch[:, :, ::-1]))
    weight = (0.2 + quality) / (1 + variation / 0.14 + bleed * 4 + jump * 3)
    ref = (weight[..., None] * other).sum(2) / (0.18 + weight.sum(2, keepdims=True))
    # Asimetría de direcciones opuestas y gradientes espaciales como testigos de movimiento.
    ring = level(skin[:, :, 5:])
    asym = np.mean(abs(ring[:, :, :4] - ring[:, :, 4:]), 2)
    tilt = np.linalg.norm(g.mean(2), axis=-1)
    movement = np.mean(abs(diff(ring) - diff(level(outer))[:, :, None]), 2)
    spec = np.maximum((skin[..., :3].mean(-1) - center.mean(-1)[:, :, None]).max(-1), 0)
    angles = np.pi / 4 * np.arange(8)
    axes = np.column_stack((np.cos(angles), np.sin(angles))) / 4
    dipole = ring @ axes
    bright = skin[:, :, 5:, :3].mean(-1) @ axes
    rot = np.linalg.norm(diff(bright), axis=-1)
    corr = (diff(bright) * diff(dipole)).sum(-1)
    coherence = np.mean(diff(level(skin)) < 0, axis=-1)
    values = [
        level(center - ref),
        level(outer - ref),
        pattern,
        level(center),
        level(center - other[:, :, 1]),
        level(center - other[:, :, 0]),
        level(ref),
        ch[:, :, 0] - ch[:, :, 1],
        center[:, :, 1] - center[:, :, 2],
        center.mean(-1) - ref.mean(-1),
        asym,
        tilt,
        movement,
        spec,
        skin[..., 3].mean(2),
        weight[:, :, 0],
        weight[:, :, 1],
        rot,
        corr,
        coherence,
        np.linalg.norm(diff(dipole), axis=-1),
    ]
    return np.stack(values, 2).astype(float)


def confirmations(a, t):
    """Con t y perfiles fijos, ninguna ventana posterior al corte entra en la comparación local."""
    i = np.arange(len(t))
    j = np.searchsorted(END, t + 1.0e-7, side="right") - 1
    head = np.median(a[:, :3], 1)
    before = a[i, np.maximum(0, j - 2)]
    at = a[i, j.clip(0, 37)]
    prior = a[i, np.maximum(0, j - 1)]
    # Escala local de la segunda diferencia anterior. Se requieren tres ventanas previas.
    recent = a[i[:, None], (j[:, None] + np.arange(-5, 1)).clip(0, 37)]
    noise = np.median(abs(np.diff(recent, 2, axis=1)), 1) / 1.65
    scale = noise + 0.035 + 0.025 * abs(head)
    events = []
    valid = []
    for step in [1, 2, 4]:
        nxt = a[i[:, None], (j[:, None] + np.arange(1, step + 1)).clip(0, 37)]
        post = nxt.mean(1)
        last = nxt[:, -1]
        delta = (at - post) / scale
        slopes = (before - at) / scale
        reversal = np.maximum(post - at, 0) / scale
        z = np.column_stack(
            [
                delta[:, :6],
                slopes[:, :3],
                ((prior - at) / scale)[:, :3],
                ((last - post) / scale)[:, :3],
                ((post - 0.10 * head) / scale)[:, :6],
                (post / (abs(head) + scale))[:, :6],
                reversal[:, :3],
                post[:, 6:],
                abs(post - at)[:, 6:],
                noise[:, :6],
            ]
        )
        ok = (j >= 2) & (j + step < 38) & (t + step * 0.25 <= 9.9 + 1e-7)
        events.append(np.where(ok[:, None], z, 0.0))
        valid.append(ok)
    return np.stack(events, 1), np.stack(valid, 1)


def physical(x, t):
    a = spatial(x)
    stage, valid = confirmations(a, t)
    # Resumen retrospectivo independiente del plazo confirmado.
    start = np.median(a[:, :3], 1)
    tail = np.median(a[:, -4:], 1)
    sigma = np.median(abs(np.diff(a, 2, axis=1)), 1) / 1.65
    s = abs(start) + sigma + 0.04
    global_x = np.column_stack(
        [
            start,
            tail,
            sigma,
            ((tail - 0.1 * start) / s)[:, :6],
            ((np.median(a[:, -8:-4], 1) - tail) / s)[:, :6],
            a[:, :, 10:].mean(1),
            a[:, :, 10:].std(1),
        ]
    )
    return stage, valid, global_x
