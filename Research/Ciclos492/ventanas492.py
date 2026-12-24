"""Confirmación retrospectiva del primer cruce de color. Sin selección de lado."""

from math import ceil, floor, isfinite

DELAYS = (0.5, 1.0, 1.5)
HORIZON = 9.9
EPS = 1e-9


def _num(x):
    if isinstance(x, (int, float)) and not isinstance(x, bool) and isfinite(x):
        return float(x)


def _prob(x):
    value = _num(x)
    if value is not None and 0 <= value <= 1:
        return value


def _list(x, n):
    if isinstance(x, (list, tuple)) and len(x) == n:
        return [_num(v) for v in x]
    return [None] * n


def _sample(y, t, step=0.5):
    """Interpolar solo entre muestras consecutivas visibles, nunca extrapolar."""
    f = (t - 0.5) / step
    if f < -EPS or f > len(y) - 1 + EPS:
        return None
    if abs(round(f) - f) <= EPS:
        return y[round(f)]
    lo = floor(f)
    a, b = y[lo], y[lo + 1]
    if a is not None and b is not None:
        return a + (b - a) * (f - lo)


def _first(d):
    """Conservar la transición original. Una ocultación durante ella deja el cruce censurado."""
    for j, z in enumerate(d):
        if z is None or z > 0.10 + EPS:
            continue
        if j == 0 or d[j - 1] is None:
            return None
        a = d[j - 1]
        return float(0.5 * (j + min(1.0, (a - 0.10) / (a - z))))


def _brief(reason):
    return dict(
        time=None,
        candidate=None,
        delay=None,
        confirmedAt=None,
        readAt=HORIZON,
        forecast=None,
        score=None,
        veto=False,
        reason=reason,
        windows=[],
        sustained=False,
        end=None,
        crossedAt8=None,
        spread=None,
        agreement=None,
        uncertainty=None,
        regional=None,
        tailDrop=None,
        confidence=None,
        rebound=None,
        event=None,
        localEvent=None,
        terminal=False,
        flat=False,
        firstPassAt=None,
        firstFrameAt=None,
    )


def _window(d, nets, t, delay, u):
    """Evidencia óptica y evolución que predijeron dos redes con la toma completa."""
    end = t + delay
    row = dict(
        delay=delay,
        through=None,
        drop=None,
        expected=None,
        neural=None,
        ok=False,
        sustained=False,
        reason="fuera de plazo",
    )
    if end > HORIZON + EPS or end > 9.5 + EPS:
        return row
    z = _sample(d, end)
    i = floor(2 * t + EPS)
    j = floor(2 * end + EPS)
    inside = d[i:j]
    if z is None or not inside or None in inside:
        return dict(row, reason="sin observación")
    # Comparar la caída con una exponencial que alcanzaría el 90 % en t.
    # La envolvente admite pendientes bastante más rápidas y más lentas.
    expected = 0.1 * (1 - 10 ** (-delay / t))
    drop = 0.1 - z
    sustained = max(*inside, z) <= 0.10 + EPS
    observed = ceil(2 * end - EPS) / 2
    predicted = [_sample(curve, end, 0.25) for curve in nets]
    neural = min(predicted) if None not in predicted else None
    row.update(
        through=observed,
        drop=drop,
        expected=expected,
        neural=neural,
        sustained=sustained,
    )
    if not sustained:
        return dict(row, reason="retorno bajo el corte")
    if drop < max(u, 0.4 * expected):
        return dict(row, reason="avance insuficiente")
    if drop > 2.5 * expected + u:
        return dict(row, reason="salto de color")
    if neural is None or neural < 0.90:
        return dict(row, reason="sin apoyo temporal")
    return dict(row, ok=True, reason="avance concordante")


def _check(r):
    if r.get("valid") != 1:
        return _brief("sin retirada")
    l = r.get("local", {})
    z = r.get("stability", {})
    b = r.get("boundary", {})
    c = r.get("clock", {})
    o = r.get("occlusion", {})
    surface = r.get("surface", {})
    out = _brief("sin escala local")
    out["forecast"] = _num(c.get("point"))
    gain = _num(l.get("gain"))
    u = _num(l.get("uncertainty"))
    if gain is None or not 0.8 <= gain <= 4 or u is None or not 0 <= u <= 1:
        return out
    u = max(0.006, u)
    d = [
        v / gain if v is not None and abs(v) <= 5 else None
        for v in _list(l.get("curve"), 19)
    ]
    candidate = _first(d)
    out.update(
        candidate=candidate,
        uncertainty=u,
        crossedAt8=d[15] <= 0.1 if d[15] is not None else None,
    )
    if candidate is not None:
        nets = [_list(c.get("recovery"), 38), _list(b.get("recovery"), 38)]
        windows = [_window(d, nets, candidate, delay, u) for delay in DELAYS]
        first = next((w for w in windows if w["ok"]), None)
        out.update(
            windows=windows,
            firstPassAt=candidate + first["delay"] if first else None,
            firstFrameAt=first["through"] if first else None,
        )
    if None in d[-2:]:
        return dict(out, reason="sin tramo final")
    end = 0.5 * (d[-2] + d[-1])
    split = [_num(l.get(k)) for k in ("left", "right", "near", "far")]
    refs = max(split) if None not in split else None
    confidence = (0.1 - refs) / u if refs is not None else None
    out.update(end=end, confidence=confidence, localEvent=_prob(l.get("event")))
    events = [_prob(x.get("event")) for x in (c, b)]
    event = min(events) if None not in events else None
    out.update(event=event)
    if candidate is None:
        return dict(out, reason="sin primer cruce observable")
    post = d[ceil(2 * candidate - EPS) - 1 :]
    rebound = max(v for v in post if v is not None) - 0.1
    sustained = (
        None not in post and rebound <= EPS and any(w["sustained"] for w in windows)
    )
    # Dos decisiones de imagen vinculadas no equivalen a dos confirmaciones independientes.
    fixed = _num(z.get("crossing"))
    regional = abs(candidate - fixed) if fixed is not None else None
    points = [_num(a.get("point")) for a in (b, c)]
    spread = max(abs(q - candidate) for q in points) if None not in points else None
    agreement = abs(points[0] - points[1]) if spread is not None else None
    registered = (_num(surface.get("support")) or 0) >= 0.55
    observed = _list(o.get("observed"), 19)
    tail = None
    if registered and None not in observed[-3:] and observed[-3] > 0.05:
        tail = (observed[-3] - observed[-1]) / observed[-3]
    # Se exige avance en el último segundo si en la malla aún quedaba color
    # claramente recuperable a los 8,5 s. El cociente cancela la ganancia desconocida.
    flat = bool(tail is not None and tail < 0.1 and observed[-1] > 0.06)
    fixed_return = bool(
        z.get("veto") and z.get("reversed") and z.get("reversals", 0) >= 3
    )
    veto = bool(
        rebound > max(0.01, 0.5 * u)
        and (fixed_return or end >= 0.10 or (refs is not None and refs >= 0.10))
    )
    terminal = bool(
        confidence is not None
        and confidence >= 1
        and max(d[-2:]) <= 0.10
        and end + u <= 0.1
        and not flat
        and not fixed_return
    )
    out.update(
        sustained=sustained,
        rebound=rebound,
        terminal=terminal,
        veto=veto,
        regional=regional,
        tailDrop=tail,
        flat=flat,
        spread=spread,
        agreement=agreement,
        score=0.0,
    )
    if veto:
        return dict(out, reason="rebote corroborado")
    if first is None:
        return dict(out, reason="sin ventana confirmatoria")
    if not sustained or not terminal:
        return dict(out, reason="final inestable")
    local = out["localEvent"]
    ends = [_prob(a.get("end")) for a in (b, c)]
    if (
        local is None
        or local < 0.80
        or event is None
        or event < 0.80
        or None in ends
        or min(ends) < 0.70
    ):
        return dict(out, reason="cruce incierto")
    if spread is None or spread > 0.80 or (regional is not None and regional > 0.5):
        return dict(out, reason="duraciones discordantes")
    score = (
        event
        * local
        * min(1.0, confidence / 2)
        / (1 + (u / 0.03) ** 2 + (spread / 0.8) ** 2)
    )
    return dict(
        out,
        time=candidate,
        delay=first["delay"],
        confirmedAt=out["firstPassAt"],
        score=score,
        reason="primer cruce corroborado",
    )


def predict(r):
    """Los tiempos son relativos a la retirada. La decisión real requiere la toma completa."""
    try:
        return _check(r)
    except (TypeError, AttributeError, ValueError, IndexError, OverflowError):
        return _brief("datos inválidos")
