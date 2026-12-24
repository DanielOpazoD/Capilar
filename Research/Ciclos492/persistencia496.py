"""Persistencia tras el primer cruce en la huella seguida. Solo observaciones del vídeo."""

from math import isfinite
from statistics import median

TIMES = tuple((i + 1) / 2 for i in range(19))


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and isfinite(x)


def _ok(x):
    return x if _num(x) else None


def _blank(reason):
    return dict(
        time=None,
        score=0.0,
        veto=False,
        reason=reason,
        contact=False,
        forecast=None,
        crossing=None,
        window=None,
        views=0,
        retained=0,
        agreement=None,
        span=None,
        observed8=None,
        conflict8=False,
        uncertainty=None,
        deficit=None,
        drop=None,
        persistence=None,
        rebound=None,
        contradictions=0,
        changing=False,
        source=None,
        side8=None,
        raw8=None,
        lateBound=None,
        priorDelta=None,
    )


def _direct(r):
    a = r.get("trajectory") or {}
    d = r.get("recenter") or {}
    if d.get("reason") not in {
        "mismo centro",
        "nuevo registro",
        "transporte local",
    } or not all(_num(a.get(k)) for k in ("score", "blanch", "distance", "area")):
        return False
    if d.get("reason") != "mismo centro" and not d.get("used"):
        return False
    return bool(
        a.get("anchor") is not None
        and a["score"] >= 0.40
        and a["blanch"] > 3
        and 0 <= a["distance"] <= 20
        and a["area"] >= 65
    )


def _curve(arr, gain):
    if (
        not isinstance(arr, (tuple, list))
        or len(arr) != 19
        or not _num(gain)
        or not 0.85 <= gain < 4
    ):
        return
    if any(x is not None and not _num(x) for x in arr):
        return
    series = [None if x is None else x / gain for x in arr]
    if any(x is not None and abs(x) > 4 for x in series):
        return
    if (
        not all(x is not None for x in series[-2:])
        or len([x for x in series if x is not None]) < 13
    ):
        return
    return series


def _chronology(y, noise):
    # Nunca reiniciar la búsqueda en un segundo cruce tras una reversión.
    cross = None
    start = None
    for i in range(1, 19):
        a, b = y[i - 1 : i + 1]
        if a is not None and b is not None and a > 0.1 >= b:
            cross = TIMES[i - 1] + 0.5 * (a - 0.1) / (a - b)
            start = i
            break
    end = (y[-2] + y[-1]) / 2
    prior = [v for v in y[-4:-2] if v is not None]
    drop = median(prior) - end if prior else None
    tail = [x for x in y[start:] if x is not None] if start is not None else []
    gap = 0 if start is None else len(y[start:]) - len(tail)
    margin = max(0.006, noise * 0.75)
    hits = sum(x > 0.10 + margin for x in tail)
    sustained = bool(len(tail) >= 2 and max(y[-2:]) <= 0.1 and gap == 0 and not hits)
    return dict(
        at=cross,
        end=end,
        drop=drop,
        after=len(tail),
        fraction=sum(x <= 0.10 for x in tail) / len(tail) if tail else 0.0,
        hits=hits,
        rebound=max(tail) - 0.10 if tail else None,
        sustained=sustained,
    )


def _gain(o, z):
    x = o.get("observed")
    if not isinstance(x, (tuple, list)) or len(x) != 19:
        return
    if _num(o.get("observed8")) and abs(o["observed8"]) > 0.005 and _num(x[15]):
        return x[15] / o["observed8"]
    if _num(o.get("end")) and abs(o["end"]) > 0.005 and all(_num(t) for t in x[-2:]):
        return median(x[-2:]) / o["end"]
    return z.get("gain")


def _views(z):
    v = z.get("views")
    if not isinstance(v, (list, tuple)) or len(v) != 5:
        return []
    fields = ("forecast", "event", "end", "agreement", "decline")
    if any(
        not isinstance(q, dict) or not all(_num(q.get(k)) for k in fields) for q in v
    ):
        return []
    return v


def _evaluate(r):
    out = _blank("identidad sin corroborar")
    if not _direct(r):
        return out
    out["contact"] = True
    z, l, o = (r.get(k) or {} for k in ("stability", "local", "occlusion"))
    v = _views(z)
    curve = _curve(l.get("curve"), l.get("gain"))
    field = _curve(o.get("observed"), _gain(o, z))
    if not v or curve is None or field is None:
        return dict(out, reason="trayectoria sin contraste cruzado")
    if not all(
        _num(x) and 0 <= x <= 1
        for x in (
            z.get("noise"),
            l.get("uncertainty"),
            o.get("uncertainty"),
            z.get("coverage"),
        )
    ):
        return dict(out, reason="incertidumbre sin definir")
    noise = max(0.006, z["noise"], l["uncertainty"], o["uncertainty"])
    local = _chronology(curve, l["uncertainty"])
    contact = _chronology(field, o["uncertainty"])
    # Cada exclusión conserva la mayor parte del tejido. Es una prueba de
    # sensibilidad a la posición, no cuatro observadores independientes.
    views = v[1:]
    timed = [q for q in views if _num(q.get("crossing"))]
    retained = [
        q
        for q in timed
        if q["crossing"] <= 9
        and q["end"] < 0.10
        and q["agreement"] >= 0.55
        and _num(q.get("overshoot"))
        and q["overshoot"] <= 0.01
    ]
    rebounds = sum(bool(q.get("reversed")) for q in views)
    # Dos registros del mismo centro, con luces y normalizaciones distintas.
    stationary = r.get("stationary") or {}
    if _num(stationary.get("end")):
        out.update(priorDelta=float(stationary["end"] - contact["end"]))
    terminal = [local["end"], contact["end"]] + [q["end"] for q in v]
    center = median(terminal)
    spread = max(terminal) - min(terminal)
    scatter = max(_ok(z.get("spread")) or 0.0, _ok(l.get("spread")) or 0.0)
    error = max(noise, 0.5 * spread, 0.5 * scatter)
    times = [x for x in (local["at"], contact["at"], v[0].get("crossing")) if _num(x)]
    if timed:
        times.append(median(q["crossing"] for q in timed))
    model = [
        x for x in (l.get("forecast"), o.get("forecast"), v[0]["forecast"]) if _num(x)
    ]
    forecast = median(model) if len(model) >= 2 else None
    cross = median(times) if len(times) >= 2 else None
    span = max(times) - min(times) if len(times) >= 2 else None
    agreement = median(q["agreement"] for q in v)
    drops = [local["drop"], contact["drop"], median(q["decline"] for q in v)]
    drop = median(drops) if all(_num(x) for x in drops) else None
    changing = bool(drop is not None and drop > 0.65 * error and min(drops) > 0)
    rebound = [t["rebound"] for t in (local, contact) if t["rebound"] is not None]
    contradiction = local["hits"] + contact["hits"]
    late = [x for x in (curve[15], field[15]) if x is not None]
    # Comprobar si la extrapolación de amplitud pudo cambiar el lado de 8 s.
    # Con recuperación monótona, la primera amplitud visible es una cota inferior.
    # No se redefine el T90 con ese extremo. Se comunica su sensibilidad.
    if l.get("first") == 0 and len(late) == 2:
        raw = [l["curve"][15], o["observed"][15]]
        out["raw8"] = max(raw)
        bounds = [_chronology(q, noise)["at"] for q in (l["curve"], o["observed"])]
        if all(_num(x) for x in bounds):
            out["lateBound"] = max(bounds)
    out.update(
        views=len(timed),
        retained=len(retained),
        window=min(local["after"], contact["after"]),
        forecast=forecast,
        crossing=cross,
        span=span,
        agreement=agreement,
        observed8=median(late) if len(late) == 2 else None,
        conflict8=bool(len(late) == 2 and min(late) < 0.1 < max(late)),
        deficit=center,
        uncertainty=error,
        drop=drop,
        changing=changing,
        persistence=min(local["fraction"], contact["fraction"]),
        rebound=max(rebound) if rebound else None,
        contradictions=contradiction,
    )
    reversal = (
        noise < 0.033
        and rebounds >= 3
        and local["hits"] >= 1
        and contact["hits"] >= 1
        and min(local["end"], contact["end"]) > 0.1
    )
    stalled = (
        min(terminal) > 0.1
        and agreement < 0.45
        and drop is not None
        and abs(drop) <= max(0.006, error * 0.5)
        and error < 0.033
        and max(q["event"] for q in v) < 0.45
    )
    abrupt = (
        cross is not None
        and cross > 7
        and min(local["drop"] or 0.0, contact["drop"] or 0.0) > 0.08
        and scatter > 0.045
    )
    if abrupt:
        return dict(out, veto=True, reason="salto terminal de color")
    if reversal or stalled:
        return dict(
            out,
            veto=True,
            reason="reversión corroborada" if reversal else "déficit persistente",
        )
    if cross is None or forecast is None or len(times) < 4:
        return dict(out, reason="cruce incompleto")
    concordance = median(q["event"] for q in v)
    quality = (
        min(1.0, z["coverage"] / 0.8)
        * agreement
        * concordance
        * (len(retained) / 4)
        * out["persistence"]
        / (1 + (error / 0.04) ** 2 + (span / 0.9) ** 2)
    )
    out.update(score=float(max(0.0, min(1.0, quality))))
    if not (local["sustained"] and contact["sustained"]) or len(retained) < 3:
        return dict(out, reason="sin persistencia espacial")
    # Una cola larga ya cerca del reposo admite algo más de ruido absoluto.
    completed_early = cross <= 6 and center < 0.065 and out["window"] >= 7
    if scatter > (0.065 if completed_early else 0.05) or error > (
        0.045 if completed_early else 0.035
    ):
        return dict(out, reason="dispersión del tejido")
    if (
        center + 0.6 * error >= 0.10
        or max(terminal) >= 0.10
        or agreement < 2 / 3
        or concordance < 0.65
    ):
        return dict(out, reason="meseta compatible con detención")
    if span > 1.0 or abs(forecast - cross) > 0.7 or quality < 0.20:
        return dict(out, reason="relojes discordantes")
    if not changing and center >= 0.065:
        return dict(out, reason="avance insuficiente")
    if out["window"] == 2 and (not changing or min(drops) < 0.007):
        return dict(out, reason="ventana truncada")
    # Las cuatro observaciones convergen dentro de un único intervalo de
    # muestreo. Si se dispersan, dar más peso al ajuste de toda la curva.
    weight = 0.80 if span <= 0.5 else 0.40
    time = float((1 - weight) * forecast + weight * cross)
    if len(late) == 2:
        if (
            time < 8
            and out["raw8"] is not None
            and max(out["raw8"], max(late)) + error <= 0.1
            and out["lateBound"] is not None
            and out["lateBound"] < 8
        ):
            out["side8"] = -1
        elif time >= 8 and min(late) > 0.1 and median(late) > 0.1 + error:
            out["side8"] = 1
    return dict(out, time=time, source="tejido", reason="cruce persistente")


def predict(r):
    """Sin metadatos, nombres, pares, etiquetas, temporizadores finales ni redes."""
    if not isinstance(r, dict):
        return _blank("entrada inválida")
    try:
        return _evaluate(r)
    except (TypeError, ValueError, AttributeError, KeyError, IndexError, OverflowError):
        return _blank("señales inválidas")
