"""Decisión individual. Toda ampliación requiere cruce regional y acuerdo independiente."""


def reader(row, regional=True, network=True, boundary=True, expand=True, adjust=True):
    if not row["valid"]:
        return None, "sin referencia inicial"
    prior = row["466S"]
    c = row["surface"]
    u = row["regional"]
    h = row["deep"]
    s = row["spatial"]
    seen = (
        regional
        and (c["score"] or 0) >= 0.6
        and (u["score"] or 0) >= 0.2
        and u["time"] is not None
    )
    patch = (
        network
        and s["support"] >= 0.75
        and s["event"] >= 0.7
        and min(s["light"], s["joint"]) >= 0.6
        and s["pointSD"] <= 0.65
    )
    late = (
        boundary
        and network
        and s["support"] >= 0.75
        and s["late"] >= 0.55
        and h["late"] >= 0.45
    )
    at = row["origin"] + 9.9
    if prior:
        if prior["side"] == 1:
            return prior, "categoría previa"
        if late:
            return None, "conflicto en 8 s"
        if (
            network
            and row["opt"] > 0.65
            and not seen
            and s["event"] < 0.6
            and h["ambiguity"] > 0.25
        ):
            return None, "compresión y desacuerdo"
        t = prior["t"]
        reason = "cifra previa"
        if adjust:
            # El reloj de región corrige solo cuando hay mayoría espacial.
            if seen and abs(u["time"] - t) < 1.25:
                w = min(0.65, u["score"])
                t += w * (u["time"] - t)
                reason = "corrección regional"
            elif (
                patch
                and t >= 5.5
                and s["pointSD"] <= 0.4
                and abs(s["point"] - t) <= 1.8
            ):
                t += 0.35 * max(-0.65, min(0.95, s["point"] - t))
                reason = "corrección espacial"
        if 0 < t < 8:
            return dict(side=-1, t=t, at=max(prior["at"], at)), reason
        return prior, "límite de cifra"
    if not expand or not seen or not patch:
        return None, "sin confirmación dual"
    t = u["time"]
    if (
        row["opt"] > 0.5
        or row["gapEnd"] > -0.7
        or u["end"] >= 0.09
        or abs(t - s["point"]) > 0.85
    ):
        return None, "contraste o acuerdo insuficiente"
    if u["score"] < 0.45 and (
        min(h["cross"], row["gpu"]["cross"]) < 0.75 or abs(t - h["point"]) > 0.8
    ):
        return None, "desacuerdo con la trayectoria"
    if boundary:
        if late and min(t, s["point"]) >= 8 and h["cross"] >= 0.85:
            return dict(t=None, side=1, at=at), "prolongado confirmado"
        if s["late"] > 0.40 or h["late"] > 0.70 or max(t, s["point"]) >= 7.9:
            return None, "lado incierto"
    if not 0 < t < 8:
        return None, "fuera de rango"
    # Dos observaciones discrepantes del centro y de la periferia cerca del límite.
    rest = row["center"]["rest"]["time"]
    if boundary and rest and rest >= 8 and t >= 7.5:
        return None, "discordancia en 8 s"
    return dict(
        side=-1, t=0.5 * (s["point"] + t) if adjust and 0 < s["point"] < 8 else t, at=at
    ), "nuevo por regiones"
