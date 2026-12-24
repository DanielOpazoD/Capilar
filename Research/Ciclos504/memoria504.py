"""Memoria temporal óptica. Solo observaciones hasta los 9,5 s de la misma toma."""

from math import exp, isfinite, log
from statistics import median

# El tiempo se mide desde la retirada. Coordenada temporal de curvatura suave.
K = 0.24
Q = tuple(exp(K * (8 - (i + 1) * 0.5)) for i in range(19))
END = exp(-K * 1.25)


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and isfinite(x)


def clip(x, lo=0.0, hi=1.0):
    return min(hi, max(lo, x))


def sigmoid(x):
    return 1 / (1 + exp(-clip(x, -20, 20)))


def empty(reason):
    return dict(
        event=None,
        late=None,
        time=None,
        reason=reason,
        persistence=None,
        stability=None,
        supported=False,
        side=None,
        deficit8=None,
        end=None,
        drop=None,
        noise=None,
        rebound=None,
        windows=0,
        repeated=0,
        influence=None,
        shift=None,
        views=0,
        lightWeight=None,
        observed=None,
        contraction=None,
    )


def series(x, g):
    if (
        not isinstance(x, (tuple, list))
        or len(x) != 19
        or not num(g)
        or not 0.85 <= g < 4
    ):
        return {}
    return {i: t / g for i, t in enumerate(x) if i >= 6 and num(t) and abs(t) <= 4}


def second(o, z):
    x = o.get("observed")
    if not isinstance(x, (tuple, list)) or len(x) != 19:
        return {}
    g = z.get("gain")
    if num(o.get("observed8")) and abs(o["observed8"]) > 0.005 and num(x[15]):
        g = x[15] / o["observed8"]
    elif num(o.get("end")) and abs(o["end"]) > 0.005 and all(num(t) for t in x[-2:]):
        g = median(x[-2:]) / o["end"]
    return series(x, g)


def jitter(y):
    d = [abs(y[i] - 2 * y[i - 1] + y[i - 2]) for i in y if i - 1 in y and i - 2 in y]
    return median(d) if len(d) >= 4 else None


def adaptive(x, l):
    # La curva cruda sirve como control de sobrecorrección. Solo mezclar si
    # disminuye la dispersión local sin desplazar demasiado el nivel terminal.
    if l.get("first") != 0:
        return x, 0.0
    raw = series(l.get("prior"), l["gain"])
    if not x.keys() <= raw.keys():
        return x, 0.0
    baseline = jitter(x)
    if baseline is None:
        return x, 0.0
    best = x
    weight = 0.0
    for w in (0.2, 0.4, 0.6):
        y = {i: v + w * clip(raw[i] - v, -0.05, 0.05) for i, v in x.items()}
        score = jitter(y) + 0.5 * median(abs(y[i] - v) for i, v in x.items())
        if score < baseline:
            best, weight, baseline = y, w, score
    return best, weight


def fit(y, lo, hi, skip=None):
    # Pendiente Theil–Sen en tiempo exponencial. La ordenada es libre para
    # que la meseta no tenga que converger artificialmente a cero.
    ids = [i for i in y if lo <= i <= hi and i != skip]
    if len(ids) < 4 or ids[-1] - ids[0] < 3:
        return None
    slope = median(
        (y[i] - y[j]) / (Q[i] - Q[j]) for i in ids for j in ids if j - i >= 2
    )
    d = median(y[i] - (Q[i] - 1) * slope for i in ids)
    end = d + (END - 1) * slope
    return d, end


def summary(y):
    fits = [
        v
        for a, b in ((9, 15), (10, 17), (11, 18), (12, 18), (13, 18), (14, 18))
        if (v := fit(y, a, b))
    ]
    if len(fits) < 4:
        return
    d = median(v[0] for v in fits)
    end = median(v[1] for v in fits[1:])
    spread = median(max(abs(a - d), abs(b - end)) for a, b in fits)
    return d, end, spread, len(fits)


def predict(r):
    if not r.get("valid") or not r.get("tracked"):
        return empty("sin seguimiento del tejido")
    l = r.get("local") or {}
    x = series(l.get("curve"), l.get("gain"))
    if (
        not {17, 18} <= x.keys()
        or len(x) < 9
        or not num(l.get("uncertainty"))
        or l["uncertainty"] < 0
        or not num(r.get("opt"))
    ):
        return empty("faltan ventanas finales")
    x, w = adaptive(x, l)
    b = second(r.get("occlusion") or {}, r.get("stability") or {})
    y = {i: 0.6 * v + 0.4 * b[i] if i in b else v for i, v in x.items()}
    center = summary(y)
    if not center:
        return empty("soporte temporal insuficiente")
    d, end, spread, count = center
    a1, a2 = summary(x), summary(b)
    corroborated = bool(a2 and {17, 18} <= b.keys())
    span = max(abs(a1[i] - a2[i]) for i in (0, 1)) if corroborated else 0.04
    jack = [v for i in range(13, 19) if i in y and (v := fit(y, 11, 18, i))]
    if not jack:
        return empty("faltan contrastes de influencia")
    worst = max(j[1] for j in jack)
    influence = max(max(q) - min(q) for q in zip(*jack))
    repeated = sum(
        abs(y[i] - y[i - 1]) < 0.0015 and abs(x[i] - x[i - 1]) < 0.002
        for i in range(12, 19)
        if i in y and i - 1 in y
    )
    noise = (
        max(0.006, 0.36 * (jitter(y) or 0), 0.38 * l["uncertainty"], spread)
        + 0.18 * span
        + 0.10 * influence
    )
    # El déficit medido y el reconstruido deben contar la misma historia.
    tail = [y[i] for i in range(15, 19) if i in y]
    observed = median(tail[-2:])
    rebound = max(0.0, max(v - min(tail[:i]) for i, v in enumerate(tail) if i))
    drop = d - end
    support = sum(v <= 0.10 for v in tail[-3:]) / 3
    robust_end = median([end, observed, worst])
    persistence = clip(
        0.45 * support
        + 0.30 * sigmoid((0.10 - worst) / noise)
        + 0.25 * sigmoid((drop - 0.01) / noise)
    )
    stability = 1 / (
        1
        + spread / 0.025
        + influence / 0.07
        + span / 0.08
        + rebound / 0.04
        + repeated * 0.1
    )
    late = sigmoid((d - 0.1) / noise)
    event = sigmoid((0.1 - robust_end + 0.35 * (drop - 0.012) - 0.45 * rebound) / noise)
    # Exigir una contracción compatible con el vecindario del T90.
    # Bajo una exponencial con T90 entre 6 y 10 s, la fracción perdida
    # en 1,25 s sería entre 0,25 y 0,38. Admitir cierta heterogeneidad.
    contraction = drop / d if d > 0.005 else None
    # Localizar el cruce únicamente dentro de la ventana observable.
    u = 1 + (0.10 - d) * (1 - END) / drop if drop > 0.004 else None
    t = 8 - log(u) / K if u and u > 0 else None
    if t is not None and not 5.5 <= t <= 9.5:
        t = None
    z = r.get("stability") or {}
    agreement = z.get("agreement")
    cross = z.get("crossing")
    holdout = l.get("holdout")
    side = None
    if not corroborated or span > 0.045:
        reason = "regiones discordantes"
    elif repeated >= 4:
        reason = "muy pocos cambios independientes"
    elif noise > 0.035 or stability < 0.4:
        reason = "memoria inestable"
    elif rebound > 0.022 or max(tail[-2:]) > 0.11:
        reason = "rebote terminal"
    elif (
        t is None
        or persistence < 0.75
        or event < 0.80
        or support < 2 / 3
        or worst > 0.10
    ):
        reason = "descenso sin persistencia"
    elif len(tail) < 3 or contraction is None or not 0.20 <= contraction <= 0.40:
        reason = "velocidad terminal incierta"
    elif drop < 0.015 or not num(holdout) or holdout > 0.02:
        reason = "cambio terminal incompatible con el tramo previo"
    elif (
        not num(agreement)
        or agreement < 0.65
        or not num(cross)
        or abs(cross - t) > 0.75
    ):
        reason = "sin apoyo regional del instante"
    elif late >= 0.55:
        side, reason = 1, "cierre tardío sostenido"
    elif late <= 0.35:
        side, reason = -1, "cierre temprano sostenido"
    else:
        reason = "lado incierto"
    return dict(
        event=event,
        late=late,
        time=t,
        reason=reason,
        persistence=persistence,
        stability=stability,
        supported=side is not None,
        side=side,
        deficit8=d,
        end=robust_end,
        drop=drop,
        noise=noise,
        rebound=rebound,
        windows=count,
        repeated=repeated,
        influence=influence,
        shift=span,
        views=2 if corroborated else 1,
        lightWeight=w,
        observed=observed,
        contraction=contraction,
    )
