"""Lectura retrospectiva. El cruce y su posición respecto de 8 s son preguntas separadas."""

from recentrar481 import direct


def observation(r, move=True, optic=True):
    return (
        r["boundary" if move else "fixed"],
        r["occlusion" if move else "stationary"] if optic else {},
    )


def reader(
    r, *, contact=True, move=True, optic=True, network=True, expand=True, correct=True
):
    if not r["valid"]:
        return None, "sin referencia inicial"
    p = r["478R"]
    n, o = observation(r, move, optic)
    h, m = r["deep"], r["long"]
    follow = not contact or (
        direct(r["trajectory"])
        and (
            not move
            or r["recenter"]["reason"]
            in ("transporte local", "nuevo registro", "mismo centro")
        )
    )
    # La extrapolación regional sin corroborar nunca certifica el cruce.
    ot = o.get("time")
    strong = ot is not None and (o.get("score") or 0) >= 0.16
    later = strong and ot >= 8
    sooner = strong and ot < 7.85
    at = r["origin"] + 9.9
    if not network:
        n = dict(
            event=h["cross"],
            end=h["end"],
            late=h["late"],
            eventSD=0,
            spread=0,
            point=h["point"],
        )
    reliable = n["event"] >= 0.93 and n["eventSD"] <= 0.09 and n["end"] >= 0.68
    confirmed = (
        reliable
        and h["cross"] >= 0.93
        and r["gapEnd"] <= -2
        and r["slopeEnd"] >= 0.25
        and (r["gap8"] - r["gapEnd"]) >= 0.95
        and m["support"] >= 0.65
        and m["loss"] is not None
        and m["loss"] <= 0.30
        and r["opt"] <= 0.50
    )
    agree_long = (
        n["late"] >= 0.60 and h["late"] >= 0.50 and n["point"] >= 8 and not sooner
    )
    agree_point = (
        n["late"] <= 0.46
        and h["late"] <= 0.52
        and n["point"] < 8
        and m["late"] <= 0.40
        and not later
    )
    if p and p["side"] == 1:
        if not reliable and not later:
            return None, "cruce prolongado incierto"
        if (o.get("end") or 0) > 0.12 and not strong:
            return None, "residuo persistente"
        if sooner and n["late"] < 0.45:
            return None, "duración discordante"
        return p, "prolongado corroborado"
    if p and p["t"] < 6.5 and r["opt"] <= 0.5:
        return p, "cifra temprana"
    if p and r["opt"] > 0.50 and (n["spread"] > 0.40 or not reliable):
        return None, "cifra sensible a compresión"
    # El mismo soporte puede desmentir el lado del reloj antiguo.
    if expand and confirmed and follow and m["event"] >= 0.80 and agree_long:
        return dict(t=None, side=1, at=at), "duración tardía corroborada"
    if p:
        if follow and later and n["point"] >= 7:
            return None, "duración regional discordante"
        if (
            correct
            and reliable
            and n["spread"] < 0.55
            and n["point"] < 8
            and abs(n["point"] - p["t"]) <= 0.9
        ):
            # Limitar el efecto de un solo reloj aun con un cruce inequívoco.
            target = n["point"]
            if follow and sooner and abs(ot - target) < 0.65:
                target = 0.65 * ot + 0.35 * target
            val = p["t"] + max(-0.30, min(0.30, 0.65 * (target - p["t"])))
            return dict(side=-1, t=float(val), at=at), "cifra ajustada"
        return p, "cifra previa"
    if not expand or not follow or not confirmed:
        return None, "evidencia incompleta"
    if (
        agree_point
        and n["spread"] < 0.4
        and 7 <= n["point"] < 8
        and (
            (m["event"] >= 0.85 and n["end"] >= 0.8)
            or (sooner and abs(ot - n["point"]) < 0.45)
        )
    ):
        val = n["point"]
        if sooner and abs(ot - val) < 0.45:
            val = (ot + val) / 2
        return dict(side=-1, t=val, at=at), "cifra corroborada"
    return None, "frontera incierta"


def conservative(r):
    """Alternativa predefinida. Solo permite filtrar o afinar una decisión existente."""
    out, why = reader(r, expand=False)
    if out is None:
        return out, why
    p = r["478R"]
    assert p and out["side"] == p["side"]
    return dict(out, at=max(out["at"], p["at"])), why
