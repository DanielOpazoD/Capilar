"""Déficit óptico a 8 s. Solo señales observadas hasta 9,5 s desde la retirada."""

from math import exp, isfinite, log
from statistics import median


def _num(x):
    return isinstance(x, (float, int)) and not isinstance(x, bool) and isfinite(x)


def _reject(reason):
    return dict(late=None, event=None, side=None, time=None, reason=reason)


def _clip(x, lo=0.0, hi=1.0):
    return min(hi, max(lo, x))


def _logistic(x):
    return 1 / (1 + exp(-_clip(x, -20, 20)))


def _tail(x, gain):
    if (
        not isinstance(x, (tuple, list))
        or len(x) != 19
        or not _num(gain)
        or not 0.85 <= gain < 4
    ):
        return None
    # 4,5 a 9,5 s. No imputar huecos que atraviesen la frontera.
    if not all(_num(t) and abs(t) <= 4 for t in x[8:]):
        return None
    return [t / gain for t in x[8:]]


def _second(o, z):
    x = o.get("observed")
    if not isinstance(x, (tuple, list)) or len(x) != 19:
        return None
    gain = z.get("gain")
    if _num(o.get("observed8")) and abs(o["observed8"]) > 0.005 and _num(x[15]):
        gain = x[15] / o["observed8"]
    elif _num(o.get("end")) and abs(o["end"]) > 0.005 and all(_num(t) for t in x[-2:]):
        gain = median(x[-2:]) / o["end"]
    return _tail(x, gain)


def _summary(y, k):
    # Trasladar los residuos de 5,5 a 9,5 s al mismo instante de comparación.
    projected = [v * exp(k * (i - 5) / 2) for i, v in enumerate(y[2:])]
    d = median(projected)
    end = median(y[-2:])
    return (
        d,
        median(projected[:5]),
        median(projected[5:]),
        median(abs(x - d) for x in projected),
        median(y[-5:-3]) - end,
        end,
    )


def predict(r):
    """Voto complementario. Los índices event y late no son probabilidades calibradas."""
    l = r.get("local") or {}
    if not r.get("valid") or not r.get("tracked"):
        return _reject("sin seguimiento del tejido")
    x = _tail(l.get("curve"), l.get("gain"))
    if (
        not x
        or not all(_num(l.get(k)) for k in ("amplitude", "coverage", "uncertainty"))
        or l["coverage"] < 0.75
        or l["amplitude"] <= 0
        or l["uncertainty"] < 0
        or not _num(r.get("opt"))
    ):
        return _reject("señal incompleta")
    aux = _second(r.get("occlusion") or {}, r.get("stability") or {})
    y = [0.75 * a + 0.25 * b for a, b in zip(x, aux)] if aux else x
    # Pendiente robusta del logaritmo antes de la posible detención.
    rates = [log(max(0.015, y[i]) / max(0.015, y[i + 2])) for i in range(4)]
    g = _clip((l["gain"] - 1.02) / 0.08)
    k = _clip(0.5 * (median(rates) + 0.27 - 0.07 * g), 0.17, 0.34) * (0.94 + 0.04 * g)
    d, pre, post, mad, _, _ = _summary(y, k)
    # Corrección de contraste continua, acotada entre -0,3 y 1,1 puntos.
    bias = 0.014 * _clip((l["amplitude"] * l["gain"] - 19) / 13) - 0.003
    corrected = d - bias
    views = [_summary(x, k)]
    if aux:
        views.append(_summary(aux, k))
    span = abs(views[-1][0] - views[0][0])
    last = max(q[5] for q in views)
    fall = min(q[4] for q in views)
    shift = abs(post - pre)
    noise = max(0.006, 0.5 * l["uncertainty"], mad) + 0.2 * span + 0.15 * shift
    late = _logistic((corrected - 0.1) / noise)
    event = _logistic((0.10 - last + 0.35 * (fall - 0.015)) / noise)
    estimate = 8 + log(corrected / 0.1) / k if corrected > 0 else None
    regions = r.get("stability") or {}
    crossing = regions.get("crossing")
    agreement = regions.get("agreement")
    # Comprobar que la caída entre 7,75 y 9,25 s sea compatible con el tramo anterior.
    ratio = fall / (last * (exp(1.5 * k) - 1)) if last > 0.005 else None
    side = None
    if r["opt"] > 0.45 or noise > 0.020:
        reason = "óptica incierta"
    elif not aux or span > 0.020 or shift > 0.035:
        reason = "falta concordancia"
    elif event < 0.80 or fall < 0.010 or max(x[-2:] + aux[-2:]) > 0.10:
        reason = "sin recuperación persistente"
    elif ratio is None or not 0.5 <= ratio <= 1.8:
        reason = "cambio brusco de velocidad"
    elif not _num(crossing) or not _num(agreement) or agreement < 0.60:
        reason = "sin corroboración regional"
    elif estimate is None or not 6.5 <= estimate <= 9.5:
        reason = "fuera del entorno de 8 s"
    elif late >= 0.5 and min(pre, post) - bias >= 0.10 - noise and crossing >= 7.75:
        side, reason = 1, "déficit compatible a 8 s y cierre posterior"
    elif late <= 0.2 and max(pre, post) - bias < 0.09 and crossing <= 7.5:
        side, reason = -1, "déficit resuelto antes de 8 s"
    else:
        reason = "frontera ambigua"
    return dict(
        late=late,
        event=event,
        side=side,
        time=estimate if side == -1 else None,
        reason=reason,
        estimate=estimate if estimate is not None and 0 <= estimate <= 9.5 else None,
        rate=k,
        raw=x[7],
        before=pre - bias,
        after=post - bias,
        deficit=corrected,
        bias=bias,
        noise=noise,
        span=span,
        ratio=ratio,
        views=len(views),
        drop=fall,
        end=last,
    )
