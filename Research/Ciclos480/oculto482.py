"""Reloj espacial auxiliar. Las imputaciones no certifican un cruce."""

import numpy as np
from oculto475 import TIMES, _fit


def _affine(samples):
    """Candidatos adicionales, en la misma cuadrícula de reposo de 468."""
    if samples is None or "frames" not in samples:
        return
    import superficie468 as sf

    ref = sf.light.axis(samples["rest"], samples["anchor"])
    if ref is None:
        return
    direction, base = ref
    axes = np.array([direction[::-1] * [1, -1], direction])
    off = sf.OFF @ axes
    points = samples["anchor"] + off
    loc = samples["centers"][:, None] + off @ samples["affine"]
    before, after = sf.points(samples, direction, points, loc)
    raw, good, drift, w = sf.reference(before, after, base, samples)
    good &= (w[:, None] >= 2) & (sf.norm(sf.OFF) <= 18)[None, :]
    return (raw - drift[:, None]).T, good.T, points


def _parse(surface, samples):
    zones = surface.get("zones", [])
    if not isinstance(zones, (list, tuple)) or len(zones) > 49:
        return
    values = np.zeros((49, 19))
    valid = np.zeros_like(values, dtype=bool)
    pos = np.zeros((49, 2))
    ids = set()
    for z in zones:
        i = z["id"]
        if type(i) is not int or i not in range(49) or i in ids:
            return
        ids.add(i)
        c = np.array(z["curve"], float)
        amplitude = float(z["strength"])
        xy = np.asarray(z["xy"], float)
        if c.shape != (19,) or xy.shape != (2,) or not np.isfinite(xy).all():
            return
        if not 2 <= amplitude < 1000:
            continue
        values[i] = np.nan_to_num(c * amplitude, nan=0, posinf=0, neginf=0)
        valid[i] = np.isfinite(c) & (abs(c) < 5)
        pos[i] = xy
    # La máscara de 468 se fija al primer instante. Abrir sólo vecinas cuya
    # visibilidad inicial faltaba, nunca zonas visibles con contraste insuficiente.
    if len(ids) >= 3 and len(ids) < 37:
        aff = _affine(samples)
        if aff is not None:
            raw, good, points = aff
            new = (~good[:, 0]) & good[:, 1:4].any(1) & (good.sum(1) >= 10)
            new[list(ids)] = False
            values[new] = np.where(good[new], raw[new], 0)
            valid[new] = good[new]
            pos[new] = points[new]
    return values, valid, pos


def reconstruct(values, visible, xy):
    """Transferir escala entre celdas próximas sin rellenar silencios globales."""
    x = np.array(values, float, copy=True)
    valid = np.asarray(visible, bool) & np.isfinite(x)
    seen = valid[:, :4].any(1) & (valid.sum(1) >= 9)
    x = np.where(valid, x, 0)[seen]
    valid = valid[seen]
    xy = xy[seen]
    start = valid.argmax(1)
    direct = (start == 0) & (x[:, 0] >= 2)
    if direct.sum() < 3:
        return
    d2 = ((xy[:, None] - xy[None, :]) ** 2).sum(2)
    kernel = np.exp(-d2 / (2 * 7.5**2)) * (d2 > 0) * (d2 <= 15**2)
    w = kernel * direct[None]
    a = x[:, 0].clip(min=2)
    orig = x / a[:, None]
    pool = w @ valid
    reference = (w @ orig) / pool.clip(0.01)
    # Estimar amplitud perdida por razón de contrastes con tejido vecino,
    # exclusivamente en los solapamientos del inicio.
    use = (
        valid[:, :8]
        & (pool[:, :8] >= 0.7)
        & (reference[:, :8] > 0.15)
        & (x[:, :8] > 1.0)
    )
    late = (start > 0) & (use.sum(1) >= 3)
    if late.any():
        sel = use[late]
        ratio = x[late, :8] / reference[late, :8].clip(0.15)
        estimate = np.nanmedian(np.where(sel, ratio, np.nan), axis=1)
        a[late] = estimate
        dev = np.nanmedian(
            np.where(sel, abs(ratio / estimate[:, None] - 1), np.nan), axis=1
        )
        accepted = (
            (estimate >= 2) & (dev < 0.15) & (estimate <= 2 * np.median(a[direct]))
        )
        late[late] = accepted
    keep = direct | late
    y = x / a[:, None].clip(0.01)
    # Ignorar un valor aislado alejado del campo óptico. El resto de los
    # métodos puede conservarlo como observación independiente.
    outlier = (pool >= 1.5) & (abs(y - reference) > 0.30) & valid
    valid &= ~outlier
    usable = valid & keep[:, None]
    kernel *= direct[None]
    den = kernel @ usable
    other = (kernel @ (y * usable)) / den.clip(0.01)
    enough = (den >= 0.8) & (((kernel > 0) @ usable.astype(int)) >= 2)
    fill = keep[:, None] & ~valid & enough
    complete = np.where(usable, y, np.where(fill, other, 0))
    weight = a.clip(max=2 * np.median(a[direct])) * (direct + 0.45 * late)
    return dict(
        direct=direct,
        late=late,
        keep=keep,
        valid=usable,
        fill=fill,
        a=a,
        y=complete,
        w=weight,
        xy=xy[keep],
        index=np.flatnonzero(seen),
    )


def _aggregate(y, weights, valid):
    w = valid * weights[:, None]
    support = w.sum(0) / weights.sum()
    good = support >= 0.50
    if not good.any():
        return np.zeros(y.shape[1]), support
    med = np.zeros(y.shape[1])
    med[good] = np.nanmedian(np.where(valid[:, good], y[:, good], np.nan), axis=0)
    radius = np.maximum(
        0.013,
        2.6
        * np.nanmedian(
            np.where(valid[:, good], abs(y[:, good] - med[good]), np.nan), axis=0
        ),
    )
    mean = med.copy()
    mean[good] += (w[:, good] * (y[:, good] - med[good]).clip(-radius, radius)).sum(
        0
    ) / w[:, good].sum(0)
    return mean, support


def _trend(y, valid, a, direct):
    # Dos campos distintos. Un cambio aditivo de luz afecta al nivel, pero
    # cancela al calcular la pendiente de cambio entre zonas.
    use = direct & valid[:, -4:].all(1)
    if use.sum() < 5:
        return None, None
    amp = a[use]
    if amp.std() < 0.09 * amp.mean():
        return None, None
    v = y[use, -4:] * amp[:, None]
    centered = amp - amp.mean()
    grad = (centered @ v) / (centered @ centered)
    return float(np.median(grad[-2:])), float(np.mean(grad[:2]) - np.mean(grad[-2:]))


def predict(surface, samples=None):
    out = dict(
        time=None,
        late=None,
        score=None,
        event=None,
        forecast=None,
        reason="sin soporte inicial",
        recovered=0,
        filled=0,
        first=0,
        coverage=None,
        end=None,
        observed8=None,
        decline=None,
        gradient=None,
        delta=None,
        agreement=None,
        uncertainty=None,
        observed=None,
        restored=None,
        directForecast=None,
        sensitivity=None,
        advancing=False,
        firstVisible=None,
    )
    if not isinstance(surface, dict) or not np.array_equal(
        surface.get("times", TIMES), TIMES
    ):
        return out
    try:
        z = _parse(surface, samples)
        if z is None:
            return out
        state = reconstruct(*z)
    except (KeyError, IndexError, TypeError, ValueError, OverflowError):
        return out
    if state is None:
        return out
    direct, valid, fill, w, y, a = (
        state[k] for k in ("direct", "valid", "fill", "w", "y", "a")
    )
    anchor = valid & direct[:, None]
    obs, support = _aggregate(y, w * direct, anchor)
    fuller, avail = _aggregate(y, w, valid | fill)
    used = support >= 0.55
    out.update(
        first=int(direct.sum()),
        firstVisible=[
            int(x) for x in np.bincount(valid.argmax(1)[state["keep"]], minlength=4)
        ],
        recovered=int(state["late"].sum()),
        filled=int(fill.sum()),
        coverage=float(support.mean()),
        observed=[
            float(x) if good else None for x, good in zip(obs, used, strict=True)
        ],
        restored=[
            float(x) if good else None
            for x, good in zip(fuller, avail >= 0.55, strict=True)
        ],
    )
    if (
        used[:5].sum() < 4
        or used.sum() < 13
        or not used[-2:].all()
        or used[-4:].sum() < 3
    ):
        return dict(out, reason="evidencia terminal insuficiente")
    # Las muestras reconstruidas se limitan al tramo inicial del ajuste;
    # los últimos cuatro instantes y el cruce usan exclusivamente datos directos.
    combined = np.where(used, 0.6 * obs + 0.4 * fuller, fuller)
    combined[-4:] = obs[-4:]
    mask = used.copy()
    mask[:12] |= (avail[:12] > 0.70) & (support[:12] >= 0.30)
    jitter = abs(np.diff(obs, 2))[used[2:] & used[1:-1] & used[:-2]]
    if not jitter.size:
        return dict(out, reason="ruido desconocido")
    spread = float(np.median(abs(y[:, -4:] - obs[-4:])[anchor[:, -4:]]))
    noise = max(0.006, 0.60 * float(np.median(jitter)), 0.22 * spread)
    est = _fit(combined, mask, noise)
    # Conservar una ruta totalmente observada al decidir si ocurrió el cruce.
    base = _fit(obs, used, noise) if (fill.any() or state["late"].any()) else est
    gain = base["gain"]
    d = obs / gain
    t = est["forecast"]
    grad, grad_drop = _trend(y, valid, a, direct)
    end = float(np.mean(d[-2:]))
    earlier = float(np.mean(d[-4:-2][used[-4:-2]]))
    decline = earlier - end
    error = abs(grad / gain - end) if grad is not None else None
    # La evidencia de detención se contrasta usando la última ventana visible.
    uncertainty = max(
        noise / gain, abs(end) * (est["gainHigh"] - est["gainLow"]) / gain / 2
    )
    crossing = used & (d <= 0.10)
    agree = (w @ ((anchor[:, -2:] & (y[:, -2:] <= 0.10 * gain)).sum(1))) / (
        w @ anchor[:, -2:].sum(1)
    )
    sensitivity = abs(base["forecast"] - t)
    growing = bool(
        grad_drop is not None
        and grad_drop / gain > 0
        and decline >= max(0.006, uncertainty * 0.8)
        and error <= 0.06
    )
    out.update(
        advancing=growing,
        directForecast=base["forecast"],
        sensitivity=sensitivity,
        score=0.0,
        event=min(est["event"], base["event"]),
        late=est["late"],
        forecast=t,
        decline=decline,
        observed8=float(d[15]) if used[15] else None,
        end=end,
        gradient=grad_drop / gain if grad_drop is not None else None,
        delta=error,
        agreement=float(agree),
        uncertainty=uncertainty,
    )
    # Cerca del extremo de la ventana, sustituir el segundo cuadro por un
    # contraste simultáneo con pendiente espacial y déficit en descenso.
    edge = bool(
        t >= 7.5
        and growing
        and crossing[-1]
        and end < 0.10
        and agree >= 0.50
        and out["event"] >= 0.65
    )
    if not (
        ((crossing[-2:].all() and agree >= 0.55) or edge)
        and out["event"] > 0.60
        and sensitivity <= 0.5
        and t <= 9.5
        and t > 1.2
    ):
        return dict(out, reason="cruce no corroborado")
    if est["holdout"] > max(0.05, noise * 2.5) or est["fit"] > max(0.05, noise * 1.5):
        return dict(out, reason="trayectoria incompatible")
    if error is not None and error > 0.06:
        return dict(out, reason="luz y tejido en desacuerdo")
    # Un rebote nítido, o un cambio que contradice la pendiente entre
    # regiones, puede deberse a la iluminación incluso con un buen ajuste.
    change = max(0.006, uncertainty * 0.8)
    if decline < -change:
        return dict(out, reason="rebote terminal")
    if decline > change and grad_drop is not None and grad_drop <= 0:
        return dict(out, reason="gradiente discordante")
    if t >= 7.5 and not growing:
        return dict(out, reason="sin caída terminal coherente")
    quality = (
        support.mean()
        * agree
        * out["event"]
        / (1 + (noise / 0.04) ** 2 + ((est["high"] - est["low"]) / 1.5) ** 2)
    )
    return dict(out, score=float(quality), time=t, reason="cruce apoyado")
