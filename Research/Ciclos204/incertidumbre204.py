"""Intervalos de déficit por ventana y localización de la incertidumbre respecto al 90 %."""

import numpy as np
from rutas204 import BUILD, read, A
from datos204 import labels


def truth(k):
    with np.load(A / f"celdas{k}.npz") as f:
        keys = f["keys"].tolist()
        seed = f["seed"]
    d = {}
    for name in [str(k), "deriva", "estres"]:
        d.update(labels(BUILD / f"ciclos{k - 5}" / name, keys))
    return seed, np.stack([d[key] for key in keys])


def curve(net):
    q = net[:, :, 42:].reshape(len(net), 4, 38, 3)
    low, mid, high = q.mean(1).transpose(2, 0, 1)
    assert np.all(low <= mid) and np.all(mid <= high)
    return mid, (mid - low).clip(0.003), (high - mid).clip(0.003), q[:, :, :, 1].std(1)


def calibrate(net, truth, seeds):
    # Ajuste simultáneo por mano en la última ventana y las cuatro anteriores.
    center, left, right, _ = curve(net)
    error = truth[:, 2:] - center
    nonconform = np.maximum(-error / left, error / right)[:, -5:].max(1)
    valid = truth[:, 1] > 0
    hands = np.unique(seeds[valid])
    scores = np.array([nonconform[valid & (seeds == s)].max() for s in hands])
    idx = int(np.ceil((len(scores) + 1) * 0.9)) - 1
    assert len(hands) > 10
    return dict(
        scale=float(np.sort(scores)[idx]),
        hands=len(scores),
        level=0.9,
        valid=int(valid.sum()),
        calibrationHits=int((scores <= np.sort(scores)[idx]).sum()),
    )


def interval(net, model):
    mid, left, right, _ = curve(net)
    return np.stack(
        [mid - model["scale"] * left, mid, mid + model["scale"] * right], -1
    )[:, -5:]


def optics(net):
    # Comparaciones locales de pendiente, margen y asimetría. Sin etiquetas.
    m, l, h, spread = curve(net)
    end = m[:, -5:]
    level = np.median(end, 1)
    uncertainty = (l[:, -5:] + h[:, -5:]).mean(1)
    slope = end @ np.array([-0.8, -0.4, 0, 0.4, 0.8])
    p = net[:, :, 41]
    candidate = m < 0.10
    count = candidate.sum(1)
    idx = np.argmax(candidate, axis=1)
    estimate = np.where(count, 0.5 + idx * 0.25, 10.0)
    row = np.arange(len(net))
    sel = np.where(count, idx, 37)
    velocity = (m[row, (sel - 1).clip(0)] - m[row, (sel + 1).clip(0, 37)]) * 2
    info = np.column_stack(
        [
            level,
            uncertainty,
            slope,
            end.std(1),
            end.max(1),
            end.min(1),
            spread[:, -5:].mean(1),
            p.mean(1),
            p.std(1),
            p.max(1),
            p.min(1),
            ((0.10 - level) / uncertainty).clip(-5, 5),
            count,
            estimate,
            velocity,
            l[row, sel],
            h[row, sel],
            (end + h[:, -5:] < 0.1).mean(1),
            (end - l[:, -5:] > 0.1).mean(1),
        ]
    )
    return info
