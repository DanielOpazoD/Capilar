"""Contrastar el cruce sobre un panel fijo y cuatro exclusiones. Sin etiquetas."""

import numpy as np
from oculto475 import TIMES, GRID, _CONT, _GAIN
from oculto482 import _parse

# Diccionario de 475 normalizado en el primer instante común, 0,5 s.
# Una parada al 89 % o al 89,5 % es una hipótesis competidora explícita.
_LIVE = _CONT.reshape(-1, TIMES.size)
_SCALE = _GAIN.ravel()
_STOP_A = np.maximum(_LIVE, _SCALE[:, None] * 0.11)
_STOP_B = np.maximum(_LIVE, _SCALE[:, None] * 0.105)
_MODELS = np.concatenate((_LIVE, _STOP_A, _STOP_B), axis=0)
_SQUARED = np.ascontiguousarray(_MODELS**2)
_ORDER = np.argsort(_SCALE)
# Una exponencial observada desde 0,5 s no identifica su latencia de inicio.
# Preferir por defecto el origen de la retirada frente a 0,2 o 0,4 s de demora.
_PENALTY = -np.log(np.repeat([0.60, 0.25, 0.15], _SCALE.size // 3))


def _panels(xy):
    """Partir en dos mitades y dividir cada mitad sobre el segundo eje."""
    order = np.lexsort((xy[:, 1], xy[:, 0]))
    keep = np.ones((5, len(order)), bool)
    j = 1
    for half in np.array_split(order, 2):
        ranks = np.lexsort((xy[half, 0], xy[half, 1]))
        for omit in np.array_split(half[ranks], 2):
            keep[j, omit] = False
            j += 1
    return keep


def _curves(x, panels):
    # Un único conjunto de celdas, posiciones y pesos iniciales por trayectoria.
    a = x[:, 0]
    y = x / a[:, None]
    mask = panels[:, :, None]
    med = np.nanmedian(np.where(mask, y, np.nan), axis=1)
    residual = y - med[:, None]
    mad = np.nanmedian(np.where(mask, abs(residual), np.nan), axis=1)
    r = np.maximum(0.015, 2.5 * mad[:, None])
    weight = panels * a.clip(max=2 * np.median(a))
    weight /= weight.sum(1, keepdims=True)
    centered = np.clip(residual, -r, r)
    track = med + (weight[:, :, None] * centered).sum(1)
    jitter = 0.6 * np.median(abs(np.diff(track[:, 4:], 2)), axis=1)
    noise = np.maximum(0.006, np.maximum(jitter, 0.25 * np.median(mad[:, -6:], axis=1)))
    return track, noise, mad, weight


def _fits(track, noise, mad):
    # Marginalización sobre tiempo y forma. La correlación temporal impide
    # tratar las 19 muestras o las zonas como réplicas independientes.
    variance = noise[:, None] ** 2 + (0.2 * mad) ** 2 + (0.023 * track) ** 2
    w = 0.65 / variance
    # Las primeras trece muestras (hasta 6,5 s) fijan una ganancia sin
    # utilizar el tramo que queremos comprobar alrededor de 8 s.
    early = np.maximum(
        0.006,
        np.maximum(
            0.60 * np.median(abs(np.diff(track[:, 4:13], 2)), axis=1),
            0.25 * np.median(mad[:, 7:13], axis=1),
        ),
    )
    pre = 0.65 / (early[:, None] ** 2 + (0.20 * mad) ** 2 + (0.023 * track) ** 2)
    pre[:, 13:] = 0
    w = np.concatenate((pre, w), axis=0)
    obs = np.concatenate((track, track), axis=0)
    cost = 0.5 * (w @ _SQUARED.T) - (w * obs) @ _MODELS.T
    loss = cost.reshape(10, 3, -1) + _PENALTY
    shifted = loss[5:] - loss[5:].min((1, 2), keepdims=True)
    support = np.exp(-shifted).sum(2)
    event = support[:, 0] / (support[:, 0] + 0.5 * support[:, 1:].sum(1))
    live = loss[:, 0]
    posterior = np.exp(live.min(1, keepdims=True) - live)
    posterior /= posterior.sum(1, keepdims=True)
    p = posterior.reshape(10, -1, len(GRID)).sum(1)
    cdf = p.cumsum(1)
    t = GRID[(cdf >= 0.5).argmax(1)]
    gain = _SCALE[_ORDER[(posterior[:5, _ORDER].cumsum(1) >= 0.5).argmax(1)]]
    late = p[5:, GRID >= 8].sum(1).clip(0, 1)
    width = GRID[(cdf[5:] >= 0.9).argmax(1)] - GRID[(cdf[5:] >= 0.1).argmax(1)]
    err = np.median(abs(track - posterior[5:] @ _LIVE), axis=1)
    return t[:5], gain, t[5:], late, event, width, err


def _cross(d):
    # Primer cruce descendente, incluso si luego rebota. Nunca reiniciar el reloj
    # aprovechando un segundo cruce más favorable.
    d = np.where(abs(d - 0.1) < 1e-10, 0.1, d)
    pos = np.flatnonzero((d[1:] <= 0.10) & (d[:-1] > 0.10))
    if not len(pos):
        return None, False, None, None
    i = int(pos[0]) + 1
    at = float(TIMES[i - 1] + 0.5 * (d[i - 1] - 0.1) / (d[i - 1] - d[i]))
    if i + 2 >= len(d):
        return at, False, None, None
    # Un segundo efectivo tras la primera muestra bajo el 10 % de déficit.
    post = d[i : i + 3]
    rebound = float(post.max() - 0.1)
    sustained = bool(rebound <= 0 and d[i:].max() <= 0.11)
    return at, sustained, float(post[0] - post[-1]), rebound


def _empty():
    return dict(
        time=None,
        forecast=None,
        late=None,
        event=None,
        score=None,
        end=None,
        decline=None,
        kept=0,
        flips=0,
        shift=None,
        crossing=None,
        sustained=False,
        stable=False,
        veto=False,
        first=0,
        coverage=None,
        noise=None,
        spread=None,
        prefix=None,
        gain=None,
        uncertainty=None,
        earlyShift=None,
        agreement=None,
        rebound=None,
        postDrop=None,
        retained=0,
        failed=0,
        delta=None,
        overshoot=None,
        crossShift=None,
        crossFlips=0,
        observed=0,
        reversals=0,
        reversed=False,
        mainFailed=False,
        endLow=None,
        endHigh=None,
        confirmed=False,
        views=[],
        reason="panel insuficiente",
    )


def predict(surface, samples=None):
    """Se recibe la malla corregida. Cada hueco excluye la celda de los 19 instantes."""
    out = _empty()
    if not isinstance(surface, dict) or not np.array_equal(
        surface.get("times", TIMES), TIMES
    ):
        return out
    try:
        z = _parse(surface, None)
        if z is None:
            return out
        x, valid, xy = z
    except (KeyError, IndexError, TypeError, ValueError, OverflowError):
        return out
    eligible = valid[:, 0] & (x[:, 0] >= 2)
    fixed = eligible & valid.all(1)
    out["first"] = int(fixed.sum())
    if fixed.sum() < 9:
        return out
    coverage = float(x[fixed, 0].sum() / x[eligible, 0].sum())
    out["coverage"] = coverage
    x, xy = x[fixed], xy[fixed]
    if (
        coverage < 0.55
        or len(np.unique(xy, axis=0)) < len(xy)
        or np.linalg.matrix_rank(xy - xy.mean(0)) < 2
    ):
        return out
    panels = _panels(xy)
    track, noise, mad, weight = _curves(x, panels)
    prefix, gain, t, late, event, width, err = _fits(track, noise, mad)
    d = track / gain[:, None]
    end = d[:, -2:].mean(1)
    decline = d[:, -4:-2].mean(1) - end
    sd = noise / gain
    norm = x / x[:, 0, None]
    agree = (
        (weight[:, :, None] * (norm[None, :, -2:] <= 0.1 * gain[:, None, None]))
        .sum(1)
        .mean(1)
    )
    views = []
    for k in range(5):
        at, sustained, drop, rebound = _cross(d[k])
        delta = float(abs(at - t[k])) if at is not None else None
        overshoot = (
            float(d[k, TIMES >= at - 1e-10].max() - 0.1) if at is not None else None
        )
        terminal = end[k] < 0.1 and agree[k] >= 0.55 and decline[k] >= -sd[k]
        consistent = (
            delta is not None and delta <= 0.65 and err[k] <= max(0.035, noise[k] * 1.5)
        )
        ok = bool(
            sustained and terminal and consistent and event[k] > 0.60 and t[k] > 1.2
        )
        # Un final no observado por falta de tiempo se distingue de una
        # contradicción observada, sea meseta persistente o rebote.
        fail = bool(
            (end[k] >= 0.1 and event[k] < 0.40 and t[k] <= 8.5)
            or (overshoot is not None and overshoot > 0.01)
            or (decline[k] < -max(0.015, sd[k]) and end[k] >= 0.1)
        )
        views.append(
            dict(
                forecast=float(t[k]),
                prefix=float(prefix[k]),
                gain=float(gain[k]),
                late=float(late[k]),
                event=float(event[k]),
                end=float(end[k]),
                decline=float(decline[k]),
                agreement=float(agree[k]),
                uncertainty=float(width[k]),
                crossing=at,
                sustained=sustained,
                postDrop=drop,
                rebound=rebound,
                delta=delta,
                overshoot=overshoot,
                reversed=bool(overshoot is not None and overshoot > 0.01),
                confirmed=ok,
                failed=fail,
            )
        )
    main = views[0]
    others = views[1:]
    kept = sum(v["confirmed"] for v in others)
    retained = sum(v["sustained"] for v in others)
    flips = int(((t[1:] >= 8) != (t[0] >= 8)).sum())
    shift = float(np.max(abs(t[1:] - t[0])))
    crossed = [q["crossing"] for q in others if q["crossing"] is not None]
    at = main["crossing"]
    cross_shift = (
        max([abs(z - at) for z in crossed], default=None) if at is not None else None
    )
    cross_flips = sum((z >= 8) != (at >= 8) for z in crossed) if at is not None else 0
    failed = sum(v["failed"] for v in others)
    reversals = sum(v["reversed"] for v in others)
    veto = bool(main["failed"] and failed >= 3)
    stable = bool(
        main["confirmed"]
        and kept == 4
        and cross_shift is not None
        and cross_shift <= 0.5
        and not cross_flips
        and ((at >= 8) == (t[0] >= 8))
        and not flips
        and shift <= 0.4 + 1e-9
        and not veto
    )
    quality = (
        coverage
        * agree[0]
        * event[0]
        * (kept / 4)
        / (1 + (width[0] / 1.5) ** 2 + (sd[0] / 0.035) ** 2 + (shift / 0.5) ** 2)
    )
    out.update(main)
    out.update(
        views=views,
        reversals=reversals,
        mainFailed=main["failed"],
        endLow=float(end.min()),
        endHigh=float(end.max()),
        kept=kept,
        retained=retained,
        observed=len(crossed),
        crossShift=cross_shift,
        crossFlips=cross_flips,
        flips=flips,
        shift=shift,
        failed=failed,
        stable=stable,
        veto=veto,
        noise=float(sd[0]),
        spread=float(np.median(mad[0, -4:]) / gain[0]),
        earlyShift=float(t[0] - prefix[0]),
        score=float(np.clip(quality, 0, 1)),
        time=float(t[0]) if stable else None,
        reason="estable"
        if stable
        else "contradicción terminal"
        if veto
        else "sin corroboración"
        if not main["confirmed"]
        else "desacuerdo espacial o temporal",
    )
    return out
