"""Buscar un extremo de dedo recién descubierto. Nunca emitir una fecha de relleno."""

from functools import lru_cache
import numpy as np
import cv2 as cv
from movimiento220 import localize
from prefijos219 import c


@lru_cache
def templates():
    # Arco distal y bordes laterales del pulpejo en la rejilla de 48 x 80.
    angles = np.linspace(-np.pi, 0, 11)
    arc = np.stack([np.cos(angles), np.sin(angles)], 1)
    points = np.vstack(
        [
            arc,
            [[-1, y] for y in [0.45, 1.0, 1.6, 2.2]],
            [[1, y] for y in [0.45, 1.0, 1.6, 2.2]],
        ]
    )
    normal = np.vstack([arc, [[-1, 0]] * 4, [[1, 0]] * 4])
    out = []
    for angle in np.deg2rad([-36, -18, 0, 18, 36]):
        rotation = np.array(
            [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
        )
        for radius in (4.1, 5.3, 6.7, 8.6, 11.0):
            a = (points - 0.24 * normal) @ rotation.T * radius
            b = (points + 0.24 * normal) @ rotation.T * radius
            shoulder = (
                np.array([[0, 1.7], [-0.35, 2.2], [0.35, 2.2]]) @ rotation.T * radius
            )
            out.append(
                np.column_stack(
                    (np.rint(np.vstack([a, b, shoulder])), np.full(41, radius))
                )
            )
    return np.array(out).astype("f")


def support(pre, post, prior=None):
    # Descontar cambios aditivos globales y estimar el área que acaba de cambiar.
    diff = post - pre
    diff -= np.median(diff, axis=(0, 1))
    energy = np.sqrt(np.mean(diff**2, axis=2))
    energy = cv.GaussianBlur(energy, (5, 5), 1.0)
    scale = max(float(np.quantile(energy, 0.965)), 10.0)
    mask = energy > max(0.09 * scale, 3.0)
    mask = cv.dilate(mask.astype("u1"), np.ones((5, 5), "u1"))
    mask[::2] = 0
    mask[:, ::2] = 0
    mask[:4] = 0
    mask[60:] = 0
    y, x = np.where(mask)
    if len(x) == 0:
        return dict(merit=0.0, xy=None)
    candidates = np.stack((x, y), 1)
    p = templates()
    coords = np.rint(candidates[:, None, None, :] + p[None, :, :, :2]).astype("i")
    u, v = coords.reshape(-1, 41, 2).transpose(2, 0, 1)
    ok = ((u >= 0) & (u < 48) & (v >= 0) & (v < 80)).all(1)
    u = u[ok]
    v = v[ok]
    if not len(u):
        return dict(merit=0.0, xy=None)
    sampled = post[v, u]
    inner = sampled[:, :19]
    outer = sampled[:, 19:38]
    dist = np.sqrt(np.mean((inner - outer) ** 2, axis=2))
    edge = dist / (dist + 15)
    arc = edge[:, :11].mean(1)
    sides = np.minimum(edge[:, 11:15].mean(1), edge[:, 15:19].mean(1))
    # Exigir un eje de tejido continuo y una oclusión localizada, no toda la imagen.
    center = np.median(inner[:, :11], axis=1)
    body = np.median(sampled[:, 38:], axis=1)
    mismatch = np.sqrt(np.mean((center - body) ** 2, 1))
    stable = energy[v[:, 38:], u[:, 38:]].mean(1)
    inside = energy[v[:, :11], u[:, :11]].mean(1)
    changed = np.minimum(1.0, inside / (0.26 * scale + 1))
    static = 1 / (1 + (stable / (0.25 * scale + 2)) ** 2)
    merit = (
        (0.52 * arc + 0.48 * sides)
        * (0.6 + 0.4 * changed)
        * (0.55 + 0.45 * static)
        / (1 + (mismatch / 63) ** 2)
    )
    if prior is not None:
        # Restringir la búsqueda al dedo que el modelo temporal vio aparecer.
        groups = np.flatnonzero(ok) // len(p)
        distance = np.linalg.norm(candidates[groups] - prior, axis=1)
        merit *= 0.30 + 0.70 * np.exp(-0.5 * (distance / 4) ** 2)
    best = int(merit.argmax())
    i, j = divmod(np.flatnonzero(ok)[best], len(p))
    return dict(
        merit=float(merit[best]),
        xy=candidates[i].tolist(),
        radius=float(p[j, 0, 2]),
        arc=float(arc[best]),
        sides=float(sides[best]),
        change=float(changed[best]),
        stable=float(static[best]),
    )


def analyze(t, x):
    orig = localize(t, x)
    if not orig:
        alternative = recover(t, x)
        if alternative is None:
            return dict(t=None, old=False, accepted=False)
        orig = dict(motion=alternative, before=None, after=None, supported=False)
    start = orig["motion"]
    a = x[(t >= start - 0.32) & (t < start - 0.05)]
    b = x[(t >= start + 0.42) & (t <= start + 0.70)]
    row = dict(
        t=start,
        old=orig["supported"],
        accepted=False,
        before=orig["before"],
        after=orig["after"],
    )
    if min(len(a), len(b)) < 3:
        return row
    pre, post = [np.median(w, axis=0).astype("f") for w in (a, b)]
    f = support(pre, post)
    r = support(post, pre)
    ids = c.at(t, start + np.linspace(-0.40, 0.70, 23))
    model = c.atlas80.run(c.tracker(), x[np.pad(ids, (0, 29), mode="edge")][None])[0][0]
    pos = model[:, 18:23, 0, :2]
    prior = np.median(pos, axis=(0, 1))
    spread = float(np.median(np.linalg.norm(pos - prior, axis=-1)))
    v = model[:, :23, :, 2].mean(axis=(0, 2))
    gain = float(np.median(v[-5:]) - np.median(v[:5]))
    focused = support(pre, post, prior)
    h = float(focused["merit"])
    margin = f["merit"] - r["merit"]
    # Criterios conjuntos. Una transición sin identidad no constituye un T90.
    direct = orig["supported"] and gain > 0.22 and h > 0.35
    shape = (
        margin > 0.055
        and f["merit"] > 0.63
        and f.get("stable", 0) > 0.78
        and gain > 0.15
        and h > 0.36
    )
    accept = bool(
        (direct or shape)
        and spread < 4.0
        and focused["xy"]
        and focused["stable"] > 0.65
    )
    return row | dict(
        post=f,
        pre=r,
        margin=margin,
        focused=focused,
        prior=prior.tolist(),
        gain=gain,
        spread=spread,
        accepted=accept,
    )


def recover(t, x):
    """Transiciones graduales. Comparar dos estados estables y localizar el primer desplazamiento."""
    if len(x) < 12 or t[-1] < 1.25:
        return None
    lag = np.searchsorted(t, t - 0.34)
    a = x.astype("f")
    sel = (t >= 0.7) & (t < t[-1] - 0.46)
    if not sel.any():
        return None
    k = np.argmax(np.where(sel, c.energy(a - a[lag]), -1))
    left = (t >= t[k] - 0.70) & (t < t[k] - 0.36)
    right = (t >= t[k] + 0.12) & (t < t[k] + 0.45)
    if min(left.sum(), right.sum()) < 3:
        return None
    pre = np.median(a[left], 0)
    post = np.median(a[right], 0)
    noise = np.quantile(c.energy(a[left] - pre), 0.9)
    delta = c.energy((post - pre)[None])[0]
    if delta < max(5, 1.8 * noise, 1.8 * np.median(c.energy(a[right] - post))):
        return None
    u = (
        (t >= t[k] - 0.46)
        & (t <= t[k] + 0.12)
        & (c.energy(a - pre) > max(2.5, 0.1 * delta, 1.2 * noise))
    )
    begins = np.flatnonzero(u[:-1] & u[1:])
    if not len(begins):
        return None
    return float(t[max(0, begins[0] - 1)])
