"""Indicadores de las 13 regiones con una ventana de decisión fija tras la retirada estimada."""

import numpy as np

from trayectoria67 import onset

HORIZON = 9.45


def sample(x, coords):
    # Interpolación bilineal sobre el mismo fotograma de las 13 zonas y su vecindad.
    u, v = coords[..., 0].clip(0, 46.9999), coords[..., 1].clip(0, 78.9999)
    a, b = u.astype(int), v.astype(int)
    dx = (u - a)[..., None]
    dy = (v - b)[..., None]
    j = np.arange(len(x))[:, None]
    return (x[j, b, a] * (1.0 - dx) + x[j, b, a + 1] * dx) * (1.0 - dy) + (
        x[j, b + 1, a] * (1.0 - dx) + x[j, b + 1, a + 1] * dx
    ) * dy


def optical(x, xy):
    anchors = xy[:, 5:]
    outer = xy[:, :1] + 1.6 * (anchors - xy[:, :1])
    p = np.concatenate([xy, outer], axis=1)
    colors = sample(x, p)
    b, g, r = np.moveaxis(100 * np.log(colors + 8.0), -1, 0)
    return np.stack((g - r, b - r, (b + g + r) / 3), axis=2)


def optical_features(x, xy, t):
    v = optical(x, xy)
    signals = v[:, :13, :]
    central = signals[:, :5, :].mean(1)
    ring = signals[:, 5:, :].mean(1)
    # Esta corona auxiliar puede incluir bordes de piel. El modelo también conserva la señal sin corregir.
    comparison = np.median(v[:, 13:, :], axis=1)
    # Referencia local simultánea y estimación de ruido residual.
    axes = np.column_stack(
        (central, ring[:, 0], (central - ring)[:, :2], (central - comparison)[:, :2])
    )
    early = (t >= 0.60) & (t < 1.60)
    late = t >= 8.75
    result = {}

    def add(name, values):
        for k, v in enumerate(values):
            result[f"{name}{k}"] = float(v)

    tail = axes[late].mean(0)
    amp = axes[early].mean(0) - tail
    add("amplitud", amp)
    for u in [2.0, 3.5, 5.0, 6.0, 7.0, 8.0]:
        window = (t >= u - 0.5) & (t < u + 0.5)
        a = axes[window].mean(0) - tail
        add(f"caida{u:g}_", a)
        add(f"fraccion{u:g}_", a[[0, 5, 6]] / np.maximum(1.0, amp[[0, 5, 6]]))
    for u in [5.0, 6.75, 7.75]:
        w = np.flatnonzero(t >= u)
        a = t[w] - t[w].mean()
        slope = -a @ axes[w] / (a @ a)
        change = -a @ signals[w, :, 0] / (a @ a)
        offset = axes[w] - axes[w].mean(0) + a[:, None] * slope
        add(f"grad{u:g}_", slope)
        add(f"ruido{u:g}_", offset.std(0))
        add(
            f"acuerdo{u:g}_",
            [
                np.median(change),
                change.std(),
                (change > 0).mean(),
                change[:5].mean() - change[5:].mean(),
            ],
        )
    add("textura", np.mean(signals[t > 5].std(1), 0))
    return result


def features(x, z, q, t, mode="anclado", aligned=None, shift=0.0):
    # Todos los cálculos posteriores al origen se limitan al primer instante elegible.
    start, j = onset(q, z, t)
    if start is None:
        return None
    start += shift
    cand = np.flatnonzero(t >= start + HORIZON)
    if not len(cand) or start < 0.5 or j >= cand[0]:
        return None
    n = int(cand[0]) + 1
    x, z, q, t = x[:n], z[:, :n], q[:, :n], t[:n] - start
    if t[-1] > 9.9:
        return None
    near = t >= 8.75
    m = z.mean(0)
    xy = m[:, :, :2]
    if mode == "anclado":
        if aligned is None:
            from registro67 import register

            xy = register(x, z, q, t)[0]
        else:
            xy = aligned[:n]
    if mode == "fijo":
        xy = np.broadcast_to(xy[np.flatnonzero(t >= 0.5)[0]], xy.shape)
    signals = optical_features(x, xy, t)
    u = q[:, near, :]
    # Dos maneras de estimar el T90. La segunda descuenta la latencia desde el cruce.
    direct = u[:, :, 2].mean(1)
    delta = (t[None, near] - u[:, :, 4]).mean(1)
    candidate = np.r_[direct, delta]
    est = float(np.median(candidate))
    by_zone = z[:, near, :, :].mean(1)
    neural = {}
    for label, w in [
        ("temprana", (t >= 0.65) & (t < 1.65)),
        ("media", (t >= 3) & (t < 4)),
        ("seis", (t >= 5.75) & (t < 6.75)),
        ("ocho", (t >= 7.5) & (t < 8.5)),
        ("fin", near),
    ]:
        g = q[:, w].mean(1)
        for k in [1, 2, 3, 4]:
            neural[f"{label}_global{k}"] = float(g[:, k].mean())
            neural[f"{label}_var{k}"] = float(g[:, k].std())
        for k in [2, 3, 4, 7]:
            s = z[:, w, :, k].mean(1)
            neural[f"{label}_region{k}"] = float(s.mean())
            neural[f"{label}_rvar{k}"] = float(s.std())
            neural[f"{label}_centro{k}"] = float(s[:, :5].mean() - s[:, 5:].mean())
    for i in range(3):
        for k in [1, 2, 3, 4]:
            neural[f"red{i}_{k}"] = float(u[i, :, k].mean())
    disp = np.linalg.norm(z[:, near, :, :2] - xy[None, near, :, :], axis=-1)
    changes = np.linalg.norm(np.diff(xy[t > 0.6], axis=0), axis=2)
    pulse = (m[t > 0.6, :, 4]).mean(1)
    vis = m[t > 0.6, :, 2]
    values = dict(
        est=est,
        spread=float(np.std(candidate)),
        diff=float(np.mean(direct - delta)),
        minprob=float(u[:, :, 1].min()),
        avgprob=float(u[:, :, 1].mean()),
        localprob=float(by_zone[:, :, 7].mean()),
        remain=float(by_zone[:, :, 3].mean()),
        maxrem=float(by_zone[:, :, 3].max()),
        vmin=float(np.mean(vis, axis=1).min()),
        latevis=float(m[near, :, 2].mean()),
        instability=float(disp.mean()),
        travel=float(changes.mean()),
        jitter=float(changes.max()),
        peak=float(pulse.max()),
        motion=float(np.linalg.norm(xy[-1] - xy[j], axis=1).mean()),
    )
    allvars = {**values, **neural, **signals}
    if not np.isfinite(list(allvars.values())).all():
        raise ArithmeticError("Señal no finita")
    from reposo67 import check

    return dict(
        start=start,
        at=start + float(t[-1]),
        stop=n,
        diagnostic=values,
        signals=allvars,
        rest=check(x, z, t, xy),
    )
