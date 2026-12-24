"""Inferir el contraste ausente entre la retirada y la primera muestra de la huella.

La predicción presupone que sigue el flujo. Sólo un cruce óptico observado y el
contraste contra una detención habilitan el reloj auxiliar. No se lee el simulador.
"""

import numpy as np

TIMES = np.arange(1, 20) * 0.5
GRID = np.arange(12, 111) * 0.1


def _dictionary():
    # Cada columna de hipótesis se parametriza por su T90 y su latencia.
    shapes = []
    for delay in (0.0, 0.2, 0.4):
        x = np.maximum(0, TIMES[None, :] - delay) / (GRID[:, None] - delay)
        shapes.append(10.0 ** (-x))
        for power in np.arange(1.6, 3.61, 0.2):
            shapes.append(1 / (1 + 9 * x**power))
        for ratio in (2.5, 4.5):
            for mix in (0.25, 0.4, 0.55, 0.70):
                # Resolver alpha para que d(T90)=0.1 exactamente.
                a, b = 0.0, 1.0
                for _ in range(32):
                    mid = 0.5 * (a + b)
                    if mix * mid**ratio + (1 - mix) * mid < 0.1:
                        a = mid
                    else:
                        b = mid
                shapes.append(mix * mid ** (ratio * x) + (1 - mix) * mid**x)
    return np.stack(shapes)


_RAW = _dictionary()
_GAIN = 1 / _RAW[:, :, 0]
_CONT = _RAW * _GAIN[:, :, None]
_STOP = np.maximum(_RAW, 0.105) * _GAIN[:, :, None]


def _quantile(p, v, q):
    order = np.argsort(v)
    idx = np.searchsorted(np.cumsum(p[order]), q * p.sum())
    return float(v[order[min(idx, len(order) - 1)]])


def _zones(surface):
    valid = []
    used = set()
    regions = surface.get("zones")
    if not isinstance(regions, (list, tuple)):
        return
    for i, z in enumerate(regions):
        if not isinstance(z, dict):
            return
        ident = z.get("id", i)
        if not isinstance(ident, int) or ident in used:
            return
        used.add(ident)
        y = np.asarray(z.get("curve"), dtype="d")
        if y.shape != (19,) or not np.isfinite(y[0]) or abs(y[0] - 1) > 0.02:
            continue
        w = float(z.get("weight") or 0)
        a = float(z.get("strength") or 0)
        if not 0 < w <= 1 or not 2 <= a < 1e4:
            continue
        mask = np.isfinite(y) & (abs(y) <= 10.0)
        if mask.sum() < 11 or mask[-4:].sum() < 2:
            continue
        valid.append((w, a, y))
    if len(valid) < 3:
        return
    w, amplitude, curves = zip(*valid)
    y = np.stack(curves)
    # Ponderación fijada al comienzo, con recorte robusto transversal en cada instante.
    w = np.array(w)
    if w.sum() < 0.55 or w.sum() ** 2 / (w @ w) < 2.5:
        return
    w = w / w.sum()
    mask = np.isfinite(y)
    present = (w @ mask) >= 0.55
    if present[:5].sum() < 4 or present.sum() < 14 or present[15:].sum() < 3:
        return
    med = np.zeros(19)
    med[present] = np.nanmedian(np.where(mask, y, np.nan)[:, present], axis=0)
    kernel = w[:, None] * mask
    y = np.where(mask, y, med)
    radius = np.maximum(0.015, 2.5 * np.median(abs(y - med), axis=0))
    track = med + np.sum(kernel * (y - med).clip(-radius, radius), axis=0) / kernel.sum(
        0
    ).clip(0.01)
    spread = float(np.median(abs(y[:, 12:] - track[12:])[mask[:, 12:]]))
    # El movimiento global correlaciona los errores regionales. No dividir por raíz de N.
    keep = present[:-2] & present[1:-1] & present[2:] & (TIMES[1:-1] >= 3)
    err = abs(np.diff(track, 2))[keep]
    noise = max(
        0.008, 0.60 * float(np.median(err)) if len(err) >= 3 else 0.04, 0.25 * spread
    )
    return (
        track,
        present,
        float(w @ amplitude),
        noise,
        _gradient(np.asarray(amplitude), y, mask),
    )


def _gradient(a, y, mask):
    # Diferencia entre zonas bajo una misma luz aditiva. Si no hay distribución
    # de amplitudes, no es identificable la contribución residual de tejido.
    use = mask[:, -3:].sum(1) >= 2
    if use.sum() < 5:
        return
    a = a[use]
    avg = a.mean()
    dx = a - avg
    if dx.std() < 0.10 * avg:
        return
    tail = np.where(mask[use, -3:], y[use, -3:], np.nan)
    residual = np.nanmedian(tail, axis=1) * a
    slope = float((dx @ (residual - residual.mean())) / (dx @ dx))
    dispersion = float(np.median(abs(residual - residual.mean() - slope * dx)) / avg)
    return slope, dispersion


def _loss(delta):
    # Huber suave para brillo o sombra local.
    return 4 * (np.sqrt(1 + 0.25 * delta**2) - 1)


def _fit(y, mask, noise):
    # El primer dato fija la escala. Las primeras 14 muestras excluyen la cola.
    scale = np.sqrt(noise**2 + (0.022 * _CONT) ** 2)
    weights = mask[None, None, :] / scale
    loss = _loss((_CONT - y) * weights)
    stopped = _loss((_STOP - y) * weights)
    # Descontar correlación entre muestras próximas.
    lc = loss.sum(2) * 0.65
    ls = stopped.sum(2) * 0.65
    prefix = loss[:, :, :14].sum(2) * 0.65
    prefix_stop = stopped[:, :, :14].sum(2) * 0.65

    def evidence(c, s):
        floor = min(c.min(), s.min())
        a = np.exp(floor - c).sum()
        b = np.exp(floor - s).sum()
        return float(a / (a + b))

    # Probabilidad relativa dentro de la familia de recuperación continua.
    joint = np.exp(lc.min() - lc)
    joint /= joint.sum()
    posterior = joint.sum(0)
    mean = np.sum(joint[:, :, None] * _CONT, axis=(0, 1))
    early = np.exp(prefix.min() - prefix)
    early /= early.sum()
    expected = np.sum(early[:, :, None] * _CONT[:, :, 14:], axis=(0, 1))
    hold = mask[14:]
    check = float(np.median(abs(expected - y[14:])[hold]))
    gain = _quantile(joint.ravel(), _GAIN.ravel(), 0.5)
    bounds = [_quantile(joint.ravel(), _GAIN.ravel(), q) for q in (0.10, 0.90)]
    low, t, high = (_quantile(posterior, GRID, q) for q in (0.1, 0.5, 0.9))
    return dict(
        forecast=t,
        low=low,
        high=high,
        late=float(posterior[GRID >= 8].sum().clip(0, 1)),
        event=evidence(lc, ls),
        prefixEvent=evidence(prefix, prefix_stop),
        gain=gain,
        gainLow=bounds[0],
        gainHigh=bounds[1],
        fit=float(np.median(abs(y - mean)[mask])),
        holdout=check,
        hidden=1 - 1 / gain,
    )


def predict(surface):
    """Resumen JSON. late y forecast son condicionales a continuidad y no prueban cruce."""
    out = dict(
        score=None,
        time=None,
        late=None,
        forecast=None,
        event=None,
        low=None,
        high=None,
        initial=None,
        hidden=None,
        noise=None,
        end=None,
        reason="sin huella",
    )
    out.update(
        gain=None,
        gainLow=None,
        gainHigh=None,
        fit=None,
        holdout=None,
        prefixEvent=None,
        tailGradient=None,
        tailSpread=None,
        disagreement=None,
    )
    if not isinstance(surface, dict):
        return out
    if not np.array_equal(surface.get("times", TIMES), TIMES):
        return dict(out, reason="tiempos incompatibles")
    try:
        confidence = float(surface.get("score") or 0)
        if not np.isfinite(confidence):
            return out
        reg = _zones(surface)
    except (ValueError, TypeError, OverflowError):
        return dict(out, reason="regiones inválidas")
    if reg is None:
        return out
    y, mask, amplitude, noise, gradient = reg
    out.update(_fit(y, mask, noise))
    gain = out["gain"]
    d = y / gain
    tail = d[-3:][mask[-3:]]
    end = float(np.median(tail))
    out.update(score=0.0, initial=amplitude * gain, noise=noise, end=end)
    if gradient is not None:
        out.update(
            tailGradient=gradient[0] / gain,
            tailSpread=gradient[1] / gain,
            disagreement=abs(gradient[0] / gain - end),
        )
    clean = mask & (d <= 0.1)
    confirm = any(clean[i] and clean[i + 1] for i in range(18))
    if not confirm or end >= 0.1 or d[mask][-1] > 0.1 + noise:
        return dict(out, reason="cruce sin sostén")
    if (
        out["event"] <= 0.6
        or out["holdout"] > max(0.05, 2.5 * noise)
        or out["fit"] > max(0.05, 1.5 * noise)
    ):
        return dict(out, reason="detención o trayectoria incompatible")
    if out["forecast"] > TIMES[mask][-1] or out["forecast"] <= GRID[0]:
        return dict(out, reason="tiempo fuera del registro")
    score = float(np.clip(confidence, 0, 1))
    score *= out["event"] / (1 + (noise / 0.04) ** 2)
    score /= 1 + ((out["high"] - out["low"]) / 1.5) ** 2 + (out["holdout"] / 0.05) ** 2
    return dict(out, score=score, time=out["forecast"], reason="cruce apoyado")
