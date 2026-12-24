"""La admisión del cruce, la decisión de lado y la cifra se contrastan por separado."""

from recentrar481 import direct


def follows(r):
    return direct(r["trajectory"]) and r["recenter"]["reason"] in (
        "transporte local",
        "nuevo registro",
        "mismo centro",
    )


def timing(r, *, zones=True, lighting=True, network=True):
    """Ajuste acotado de una cifra ya aceptada. El lado y el instante de emisión se conservan."""
    p, q = r["478R"], r["486"]
    if not p or p["side"] == 1 or p["t"] < 6.5:
        return p
    c = r["clock"]
    z = r["stability"] if zones else {}
    l = r["local"] if lighting else {}
    base = p["t"]
    target = q["t"]
    radius = 0.30
    if network and c["event"] >= 0.85 and c["end"] >= 0.72 and c["beforeSD"] < 0.35:
        target = 0.45 * q["t"] + 0.55 * c["before"]
        radius = 0.25 if c["lateSD"] <= 0.20 else 0.16
    if follows(r):
        # Las dos referencias deben seguir contando el mismo episodio al retirar sectores.
        if (
            z.get("time")
            and l.get("time")
            and max(z["time"], l["time"]) < 8
            and abs(z["time"] - l["time"]) <= 0.4
        ):
            target = 0.15 * target + 0.85 * (z["time"] + l["time"]) / 2
            radius = 0.30
        elif (l.get("uncertainty") or 0) > 0.02 or z.get("veto"):
            radius = min(radius, 0.12)
    return dict(p, t=float(base + max(-radius, min(radius, target - base))))


def reader(
    r, *, zones=True, lighting=True, network=True, expand=True, veto=True, adjust=True
):
    if not r["valid"]:
        return None, "sin retirada identificable"
    z = r["stability"] if zones else {}
    l = r["local"] if lighting else {}
    b, h, m = r["boundary"], r["deep"], r["long"]
    c = r["clock"] if network else dict(b, before=b["point"])
    p = r["478R"]
    # Un rebote es una contradicción observada. No basta la falta de observación.
    rebounds = z.get("veto") and z.get("reversed") and z.get("reversals", 0) >= 3
    ls = l.get("observed8")
    margin = l.get("uncertainty")
    residual = l.get("end")
    if p:
        if (
            veto
            and follows(r)
            and rebounds
            and (
                not l.get("time")
                or (ls is not None and ls > 0.10 + (margin or 0))
                or c["event"] < 0.9
            )
        ):
            return None, "rebote en el tejido seguido"
        if p["side"] == 1:
            return p, "prolongado previo"
        a = timing(r, zones=zones, lighting=lighting, network=network) if adjust else p
        return a, ("cifra ajustada" if a["t"] != p["t"] else "cifra previa")
    if not expand or not follows(r):
        return None, "sin contacto corroborado"
    if r["opt"] > 0.45 or (zones and z["veto"]) or m["support"] < 0.65:
        return None, "señal no reproducible"
    # Criterio de cruce para nuevas lecturas. No se utiliza la duración aún.
    if (
        min(c["event"], b["event"]) < 0.96
        or min(c["end"], b["end"]) < 0.78
        or h["cross"] < 0.85
        or m["event"] < 0.80
    ):
        return None, "cruce no confirmado"
    if r["gapEnd"] > -1.25 or r["slopeEnd"] < 0.25 or r["gap8"] - r["gapEnd"] < 0.95:
        return None, "trayectoria terminal débil"
    if lighting and (
        margin is None
        or margin > 0.03
        or residual is None
        or residual >= 0.095
        or ls is None
    ):
        return None, "referencia de luz incierta"
    at = r["origin"] + 9.9
    # Exigir que el déficit aún fuese visible al límite y luego disminuyera.
    late = not lighting or (ls > 0.10 + margin and (l.get("decline") or 0) > 0.015)
    if (
        late
        and min(c["late"], b["late"], h["late"]) >= 0.5
        and c["point"] >= 8
        and not (z.get("time") and z["time"] < 8)
    ):
        return dict(side=1, t=None, at=at), "prolongado con déficit a 8 s"
    # Aceptar nuevas cifras solo con apoyo del tejido y de la duración.
    early = not lighting or ls <= 0.10 + margin * 0.5
    optical = (z.get("kept", 0) >= 3 and z.get("sustained")) or (
        l.get("time") and l["time"] < 8
    )
    if (
        early
        and max(c["late"], b["late"], h["late"]) < 0.46
        and (
            optical
            or (
                min(c["event"], b["event"], h["cross"], m["event"]) >= 0.96
                and r["gapEnd"] <= -2.5
            )
        )
        and 7 <= c["point"] < 8
        and 7 <= b["point"] < 8
    ):
        t = 0.6 * c["before"] + 0.4 * b["point"]
        if l.get("time") and abs(l["time"] - t) < 0.4 and l["time"] < 8:
            t = (t + l["time"]) / 2
        return dict(side=-1, t=t, at=at), "cifra con acuerdo regional"
    return None, "lado de 8 s incierto"
