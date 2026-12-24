"""Cronometría óptica por zonas. Solo recibe observaciones de una película."""

from math import isfinite, sqrt
from statistics import median

TIMES = tuple(0.5 * i for i in range(1, 20))


def _number(x):
    return isinstance(x, (int, float)) and isfinite(x)


def _quantile(pairs, p):
    a = sorted((v, w) for v, w in pairs if v is not None and w > 0)
    if not a:
        return None
    target = p * sum(w for _, w in a)
    for v, w in a:
        target -= w
        if target <= 1e-12:
            return float(v)
    return float(a[-1][0])


def _cross(a, b, level):
    t, y = a
    u, z = b
    if u - t > 1 or not y > level >= z:
        return None
    return float(t + (u - t) * (y - level) / (y - z))


def _first(points, level):
    # Tres observaciones consecutivas, al menos dos por debajo del corte.
    for j in range(1, len(points) - 1):
        x = _cross(points[j - 1], points[j], level)
        if x is None:
            continue
        t = points[j][0]
        window = [y for u, y in points[j : j + 3] if u - t <= 1.0]
        if len(window) >= 2 and sum(y <= level for y in window) >= 2:
            return x
    return None


def _zone(z, k):
    """Un cruce temprano aislado no constituye evidencia de final."""
    xy = z.get("xy")
    out = dict(
        id=z.get("id", k),
        xy=xy,
        time=None,
        visible=None,
        end=None,
        noise=None,
        low=None,
        high=None,
        weight=0.0,
        support=0.0,
        slope=None,
        reason="sin soporte",
    )
    curve = z.get("curve")
    w = z.get("weight")
    strength = z.get("strength")
    if (
        not isinstance(curve, (tuple, list))
        or len(curve) != len(TIMES)
        or not _number(w)
        or w <= 0
        or not _number(strength)
        or strength < 2
    ):
        return out
    pts = [(t, y) for t, y in zip(TIMES, curve, strict=True) if _number(y)]
    tail = [y for t, y in pts if t >= 8.5]
    if len(pts) < 10 or pts[0][0] != 0.5 or abs(pts[0][1] - 1) > 0.02 or len(tail) < 2:
        return out
    end = median(tail)
    # Ruido local por residuo de interpolación. No asumir réplicas independientes.
    dev = [
        abs(y - 0.5 * (a + b))
        for (s, a), (t, y), (u, b) in zip(pts, pts[1:], pts[2:])
        if t >= 3 and u - s == 1
    ]
    noise = max(0.006, 1.21 * median(dev) if len(dev) >= 3 else 0.035)
    weight = w * min(1.0, strength / 7) / (1 + (noise / 0.04) ** 2)
    # Estabilizar solo la raíz, sin llenar intervalos ausentes.
    smooth = pts[:]
    for i in range(1, len(pts) - 1):
        s, a = pts[i - 1]
        t, y = pts[i]
        u, b = pts[i + 1]
        if u - s == 1:
            smooth[i] = (t, 0.5 * y + 0.25 * (a + b))
    slope = (tail[-1] - tail[0]) / (pts[-1][0] - next(t for t, _ in pts if t >= 8.5))
    out.update(
        end=float(end),
        noise=float(noise),
        weight=float(weight),
        support=len(pts) / 19,
        slope=float(slope),
        reason="sin cruce sostenido",
    )
    visible = _first(smooth, 0.10)
    if visible is None:
        return out
    out["visible"] = visible
    # Un brillo local de varios fotogramas puede fingir un primer cruce.
    # Si el déficit regresa durante dos puntos contiguos, no elegir a posteriori
    # entre la caída transitoria y la siguiente.
    rebound = any(
        t > visible and u - t <= 1 and min(y, z) > 0.16
        for (t, y), (u, z) in zip(smooth, smooth[1:])
    )
    if rebound or end > 0.10 or tail[-1] > 0.10 + min(0.03, noise) or slope > 0.06:
        out["reason"] = "repunte o residuo"
        return out
    # Estimar la diferencia entre la amplitud de reposo y la de la primera
    # ventana visible. La raíz ajustada jamás habilita un cruce por sí sola.
    initial = [(1 - y) * 0.5 / (t - 0.5) for t, y in pts if 0.5 < t <= 1.5]
    early = min(0.30, max(0.0, median(initial))) if initial else 0.0
    level = 0.10 * (1 + early)
    shifted = _first(smooth, level)
    estimate = visible if shifted is None else min(visible, max(visible - 0.5, shifted))
    tol = min(0.05, noise)
    low = _first(smooth, level + tol)
    high = _first(smooth, 0.10 - tol)
    out.update(
        time=estimate,
        low=max(0.0, min(estimate, low if low is not None else estimate) - 0.25),
        high=(
            high + 0.25
            if high is not None and high >= visible and end <= 0.10 - tol
            else None
        ),
        reason="cruce observado",
    )
    return out


def predict(surface):
    """Devuelve una medición auxiliar, nunca una decisión clínica de T90."""
    if isinstance(surface, dict) and "surface" in surface:
        surface = surface["surface"]
    out = dict(
        time=None,
        score=None,
        quality=None,
        spread=None,
        end=None,
        support=0.0,
        low=None,
        high=None,
        detail=[],
        reason="sin superficie",
        zones=0,
        valid=0,
        crossed=0,
        vote=0.0,
        endHigh=None,
        lateSlope=None,
        visible=None,
        stable=False,
    )
    if not isinstance(surface, dict) or not isinstance(surface.get("zones"), list):
        return out
    if tuple(surface.get("times") or TIMES) != TIMES:
        return dict(out, reason="tiempos incompatibles")
    z = surface["zones"]
    if any(not isinstance(v, dict) for v in z) or len(
        {v.get("id", i) for i, v in enumerate(z)}
    ) != len(z):
        return dict(out, reason="regiones inválidas")
    rows = [_zone(v, i) for i, v in enumerate(z)]
    valid = [v for v in rows if v["weight"] > 0]
    yes = [v for v in valid if v["time"] is not None]
    out.update(zones=len(rows), valid=len(valid), crossed=len(yes), detail=rows)
    if len(valid) < 3:
        return out

    def q(k, p=0.5, rr=valid):
        return _quantile(((r[k], r["weight"]) for r in rr), p)

    total = sum(r["weight"] for r in valid)
    reached = sum(r["weight"] for r in yes)
    vote = reached / total
    end = q("end")
    upper = q("end", 0.8)
    support = (
        sum(v["support"] * v["weight"] for v in valid) / total * len(valid) / len(rows)
    )
    out.update(
        end=end,
        endHigh=upper,
        vote=vote,
        lateSlope=q("slope"),
        support=support,
        quality=support / (1 + (q("noise") / 0.04) ** 2),
        score=0.0,
        reason="sin mayoría regional",
    )
    if len(yes) < 3 or vote < 0.55 or end > 0.10:
        return out
    # Sostener el consenso incluso si una región tiene más contraste.
    effective = reached**2 / sum(r["weight"] ** 2 for r in yes)
    if effective < 2.5:
        return dict(out, reason="soporte concentrado")
    time = q("time", rr=yes)
    spread = 0.5 * (q("time", 0.84, yes) - q("time", 0.16, yes))
    low = q("low", 0.16, yes)
    finite = sum(r["weight"] for r in valid if r["high"] is not None)
    high = q("high", 0.84, yes) if finite >= 0.60 * total else None
    score = support * vote * min(1.0, sqrt(effective / 5)) / (1 + (spread / 0.90) ** 2)
    confidence = score / (1 + (q("noise") / 0.04) ** 2)
    stable = (
        high is not None
        and upper < 0.10
        and spread <= 0.60
        and vote >= 0.7
        and confidence >= 0.40
    )
    return dict(
        out,
        time=time,
        spread=spread,
        visible=q("visible", rr=yes),
        low=low,
        high=max(high, time) if high is not None else None,
        score=min(1.0, confidence),
        stable=stable,
        reason="concordancia regional" if stable else "consenso parcial",
    )
