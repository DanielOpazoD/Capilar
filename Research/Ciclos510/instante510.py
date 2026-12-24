"""Hipótesis de T90 hasta 8 s y corroboración en muestras posteriores.

Los tiempos son condicionales a que exista recuperación. Ni el retraso de
detección ni el resultado de la corroboración desplazan la hipótesis guardada.
"""

from functools import lru_cache
from math import exp, isfinite

import numpy as np

PREFIX = (11, 13, 15, 16)
TIMES = np.arange(1, 20) * 0.5
GRID = np.arange(12, 112) / 10


@lru_cache(maxsize=1)
def _bank():
    # Trayectorias con D(T90)=0,10. El margen de la malla evita acumular masa en 8 s.
    models = []
    for delay in (0.1, 0.3):
        u = np.maximum(TIMES[None, :] - delay, 0) / (GRID[:, None] - delay)
        for power in (1.9, 2.2, 2.5, 2.8, 3.1, 3.4):
            models.append(1 / (1 + 9 * u**power))
        for power in (0.8, 1, 1.2, 1.4):
            models.append(0.1 ** (u**power))
        for ratio in (3, 4.5, 6):
            for mix in (0.35, 0.50, 0.65):
                a, b = 0.0, 1.0
                for _ in range(40):
                    z = 0.5 * (a + b)
                    if mix * z**ratio + (1 - mix) * z < 0.1:
                        a = z
                    else:
                        b = z
                models.append(mix * z ** (ratio * u) + (1 - mix) * z**u)
    return np.concatenate(models), np.tile(GRID, len(models))


def _num(v):
    return type(v) in (int, float) and isfinite(v)


def _clip(v, a=0.0, b=1.0):
    return min(b, max(a, v))


def _sigmoid(v):
    return 1 / (1 + exp(-_clip(v, -25, 25)))


def _values(raw, f):
    if (
        not isinstance(raw, (list, tuple))
        or len(raw) != 19
        or not _num(raw[f])
        or not 0.25 <= raw[f] <= 3
    ):
        return None
    # luz488 puede escalar toda la curva con un factor retrospectivo si falta
    # la primera muestra. Dividir por el mismo anclaje lo cancela salvo redondeo.
    return np.array(
        [
            v / raw[f] if i >= f and _num(v) and abs(v) < 4 else np.nan
            for i, v in enumerate(raw)
        ]
    )


def _prefix(x, f, amplitude):
    models, t = _bank()
    gain = models[:, f]
    pred = models / gain[:, None]
    # Corrección suave de la respuesta óptica con la amplitud de arranque.
    bias = 0.015 * np.clip((amplitude / gain - 21) / 10, -1, 1)
    pred += 4 * bias[:, None] * pred * (1 - pred)
    scale = np.sqrt(0.015**2 + (0.03 * pred) ** 2)
    loss = 4 * (np.sqrt(1 + ((pred[:, :16] - x[:16]) / (2 * scale[:, :16])) ** 2) - 1)
    score = np.nancumsum(loss, axis=1)[:, np.array(PREFIX) - 1]
    weights = np.exp(-0.65 * (score - score.min(0)))
    weights /= weights.sum(0)
    mean = (weights * t[:, None]).sum(0)
    spread = np.sqrt((weights * (mean - t[:, None]) ** 2).sum(0))
    late = (weights * (t[:, None] >= 8)).sum(0)
    curve = []
    for i, n in enumerate(PREFIX):
        if (
            np.isfinite(x[:n]).sum() >= (9 if n == 16 else 7)
            and np.isfinite(x[n - 3 : n]).sum() >= 2
        ):
            curve.append(
                dict(
                    at=n * 0.5,
                    time=float(mean[i]),
                    late=float(_clip(late[i])),
                    width=float(spread[i]),
                )
            )
    # Proyección y alternativa de detención. Ambas quedan congeladas a los 8 s.
    p = weights[:, -1]
    projected = np.sum(pred * p[:, None], axis=0)
    # Si el cruce ya ocurrió al reaparecer el tejido solo hay una cota.
    level = np.minimum(1.0, 0.1 / gain)
    cutoff = float(np.sum(p * (level + 4 * bias * level * (1 - level))))
    return curve, cutoff, projected


def _empty(reason):
    return dict(
        time=None,
        width=None,
        late=0.5,
        event=0.0,
        curve=[],
        support=0,
        sustained=False,
        confirmed=False,
        reason=reason,
        noise=None,
        end=None,
        drop=None,
        forecast=None,
        shift=None,
        views=0,
        fit=None,
    )


def predict(r):
    if not isinstance(r, dict) or not r.get("valid") or not r.get("tracked"):
        return _empty("sin seguimiento del tejido")
    local = r.get("local")
    if not isinstance(local, dict):
        return _empty("sin curva local")
    f = local.get("first")
    amp = local.get("amplitude")
    if type(f) != int or not 0 <= f <= 3 or not _num(amp) or not 0 < amp <= 100:
        return _empty("anclaje inicial ausente")
    x = _values(local.get("curve"), f)
    if x is None or np.isfinite(x[:16]).sum() < 7:
        return _empty("prefijo insuficiente")
    occ = r.get("occlusion")
    other = _values(occ.get("observed"), f) if isinstance(occ, dict) else None
    y = x.copy()
    if other is not None:
        y += 0.4 * np.nan_to_num(other - x)
    curve, cut, projection = _prefix(y, f, amp)
    result = _empty("faltan observaciones cerca de ocho segundos")
    result["curve"] = curve
    if not curve or curve[-1]["at"] != 8:
        return result
    last = curve[-1]
    shift = max(abs(q["time"] - last["time"]) for q in curve[-3:])
    fit = float(np.nanmedian(abs(y[:16] - projection[:16])))
    result.update(
        time=last["time"],
        late=last["late"],
        width=last["width"],
        shift=shift,
        fit=fit,
        reason="sin comprobación posterior",
    )
    # Las tres muestras siguientes sirven únicamente para corroborar o vetar.
    tail = np.flatnonzero(np.isfinite(y[16:])) + 16
    result["support"] = len(tail)
    if len(tail) < 2 or tail[-1] != 18 or not _num(r.get("opt")):
        return result
    support = tail[-2:]
    level = float(y[support].mean())
    forecast = float(projection[support].mean())
    start = float(np.nanmedian(y[13:16]))
    fall = start - level
    observed = level / cut * 0.10
    rebound = max(0.0, float(y[tail[-1]] - np.min(y[tail[:-1]])))
    d = np.diff(y[:16], 2)
    jitter = float(np.nanmedian(abs(d))) if np.isfinite(d).sum() >= 3 else 0.07
    paired = other is not None and np.isfinite(other[support]).all()
    gap = float(abs(np.mean(other[support] - x[support]))) if paired else 0.025
    noise = max(0.007, 0.42 * jitter, 0.55 * fit) + 0.20 * gap + 0.02 * _clip(r["opt"])
    # La hipótesis nula del contraste detiene el cambio cerca del 90 %.
    plateau = max(cut * 1.05, forecast)
    delta = (abs(level - plateau) - abs(level - forecast)) / noise
    terminal = (cut - level - rebound * 0.45) / noise
    change = (fall - 0.012 - rebound * 0.45) / noise
    event = _sigmoid(0.72 * terminal + 0.55 * delta + 0.32 * _clip(change, -2, 2))
    sustained = bool(np.max(y[support]) < cut and rebound < 0.025)
    if not sustained:
        reason = "recuperación sin persistencia"
    elif fit > 0.03 or gap > 0.035 or noise > 0.030:
        reason = "señal local inestable"
    elif last["time"] > 9.5 or last["width"] > 0.8 or shift > 0.9:
        reason = "hipótesis temporal imprecisa"
    elif event < 0.80 or abs(level - forecast) > max(0.025, 1.8 * noise):
        reason = "cierre distinto al previsto"
    else:
        reason = "hipótesis corroborada"
    result.update(
        event=event,
        confirmed=reason == "hipótesis corroborada",
        sustained=sustained,
        reason=reason,
        noise=noise,
        end=observed,
        drop=fall * 0.10 / cut,
        forecast=0.10 * forecast / cut,
        views=2 if paired else 1,
    )
    return result
