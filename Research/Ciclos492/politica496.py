"""La recuperación, el lado de ocho segundos y el tiempo puntual requieren evidencia distinta."""

from statistics import median


def clock(r, window=True, tissue=True, network=True, risk=True):
    """Cambiar solo la cifra de 489T, con topes de desplazamiento y el mismo origen."""
    p = r["489T"]
    if not p or p["side"] == 1:
        return p
    t = p["t"]
    w, z, n, d = r["windows"], r["tissue"], r["dual"], r["risk"]
    opt = []
    if window and w["time"] and w["time"] < 8:
        opt.append(w["time"])
    if tissue and z["time"] and z["time"] < 8 and z["side8"] == -1:
        opt.append(z["time"])
    if network and (n["event"] < 0.60 or (risk and d["event"] < 0.50)):
        return p
    if opt and r["tracked"] and max(opt) < 6.5 and max(opt) - min(opt) < 0.50:
        target = median(opt)
        if abs(target - t) <= 1.3 and (not risk or d["late"] < 0.30):
            return dict(p, t=t + max(-0.48, min(0.48, 0.55 * (target - t))))
    if network and t >= 6.5 and n["low"] >= 0.70 and n["beforeSD"] <= 0.5:
        # La media condicionada a <8 adelanta incluso si los relojes aún ven avance.
        # Mezclar los relojes continuos antes de acotar la cifra al lado admitido.
        continuous = [n["point"], r["clock"]["point"], r["boundary"]["point"]]
        if max(continuous) - min(continuous) <= 0.85:
            target = min(7.97, median(continuous))
            if abs(target - t) < 1:
                if opt and r["tracked"] and max(opt) - min(opt) < 0.50:
                    physical = median(opt)
                    if abs(physical - target) <= 0.85:
                        target = 0.65 * target + 0.35 * physical
                if target < t and not opt:
                    return p
                radius = (
                    0.20
                    if opt or (risk and d["late"] >= 0.45 and n["point"] > 7.8)
                    else 0.12
                )
                return dict(p, t=t + max(-radius, min(radius, 0.46 * (target - t))))
    if opt and r["tracked"] and max(opt) - min(opt) < 0.50:
        target = median(opt)
        if abs(target - t) < 1.3:
            factor = 0.58 if len(opt) > 1 else 0.42
            return dict(p, t=t + max(-0.40, min(0.40, factor * (target - t))))
    if not network or (risk and d["late"] > 0.50) or n["beforeSD"] > 0.4:
        return p
    a, b = n["before"], r["clock"]["before"]
    if abs(a - b) > 0.4 or abs(a - t) > 0.95 or n["low"] < 0.75:
        return p
    target = 0.5 * (a + b)
    return dict(p, t=t + max(-0.23, min(0.23, 0.45 * (target - t))))


def opening(r, window, tissue, network, risk):
    w, z, n, d = r["windows"], r["tissue"], r["dual"], r["risk"]
    if not r["tracked"]:
        return None, "contacto insuficiente"
    if (tissue and z["veto"]) or (window and w["veto"]):
        return None, "contradicción regional"
    region = tissue and z["time"] is not None and z["side8"] is not None
    optical = window and w["time"] is not None
    if (tissue and not region) or (not region and not optical):
        return None, "cruce sin persistencia"
    # El déficit casi nulo tras un cruce temprano aporta evidencia incluso con poco contraste.
    clear = (
        region
        and z["side8"] == -1
        and z["time"] < 6
        and z["deficit"] < 0.05
        and z["agreement"] >= 0.75
        and (not network or abs(n["point"] - z["time"]) <= 0.8)
    )
    if network and not clear and (n["event"] < 0.73 or n["last"][0] < 0.60):
        return None, "red sin evidencia terminal"
    if risk and d["event"] < (0.6 if clear else 0.78):
        return None, "confianza insuficiente en el cruce"
    votes = []
    if region:
        votes.append(z["side8"])
    if optical:
        votes.append(1 if w["time"] >= 8 else -1)
    if min(votes) != max(votes):
        return None, "desacuerdo entre zonas"
    side = votes[0]
    clocks = [r["clock"]["late"], r["boundary"]["late"]]
    if network:
        clocks.append(n["late"])
    if risk:
        clocks.append(d["late"])
    prospect = median(clocks)
    at = r["origin"] + 9.9
    if side == 1:
        if region and z["time"] < 8.5:
            return None, "déficit demasiado cerca de ocho"
        if prospect < 0.50 or min(clocks) < 0.40 or (network and n["point"] < 8):
            return None, "prolongación incierta"
        return dict(t=None, side=1, at=at), "prolongado corroborado"
    if prospect > 0.32 or max(clocks) > 0.55 or (region and z["time"] > 7.5):
        return None, "cifra cerca del límite"
    primary = w["time"] if optical else z["time"]
    reference = n["before"] if network else r["clock"]["before"]
    if abs(primary - reference) > 1.0:
        return None, "duraciones incompatibles"
    t = 0.65 * primary + 0.35 * reference
    return (
        dict(t=t, side=-1, at=at),
        "cifra con seguimiento y ventana"
        if optical
        else "cifra con persistencia regional",
    )


def decide(
    r,
    *,
    window=True,
    tissue=True,
    network=True,
    risk=True,
    expand=True,
    veto=True,
    adjust=True,
):
    if not r["valid"]:
        r.update({"496T": None, "496": None, "reason": "sin retirada identificada"})
        return r
    risk = risk and network
    p = r["489T"]
    r["496T"] = clock(r, window, tissue, network, risk) if adjust else p
    if p:
        w, z, d, n = r["windows"], r["tissue"], r["risk"], r["dual"]
        if (
            veto
            and not r["484R"]
            and (
                (not r["tracked"] and p["side"] == -1 and r["boundary"]["late"] >= 0.60)
                or (risk and d["event"] < 0.60)
            )
        ):
            result, why = None, "sin seguimiento o cruce cuestionado"
        elif veto and tissue and z["veto"]:
            result, why = None, "salto o retorno regional"
        elif (
            veto
            and window
            and w["veto"]
            and (
                not risk or d["event"] < 0.85 and (not r["490"] or n["last"][0] < 0.75)
            )
        ):
            result, why = None, "rebote y cruce incierto"
        elif veto and network and risk and n["event"] < 0.65 and d["event"] < 0.60:
            result, why = None, "dos estimaciones cuestionan el cruce"
        else:
            result = r["496T"]
            why = "cifra revisada" if p != result else "lectura conservada"
    elif expand:
        result, why = opening(r, window, tissue, network, risk)
    else:
        result, why = None, "sin ampliar"
    r.update({"496": result, "reason": why})
    return r
