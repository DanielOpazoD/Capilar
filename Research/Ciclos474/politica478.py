"""Regla individual. Distingue evidencia de recuperación de evidencia de duración."""


def reader(r, contact=True, hidden=True, optical=True, network=True, expand=True):
    if not r["valid"]:
        return None, "sin referencia inicial"
    prior = r["472R"]
    a, b, n = r["contact"], r["hidden"], r["long"]
    h, s = r["deep"], r["spatial"]
    enough = n["support"] >= 0.65 and n["loss"] is not None
    covered = not contact or (
        (a["score"] or 0) >= 0.4
        and a["distance"] is not None
        and a["distance"] <= 20
        and (a["blanch"] or 0) > 4
    )
    visible = not optical or (enough and r["opt"] < 0.6 and n["loss"] <= 0.30)
    aligned = not hidden or (
        b["late"] is not None
        and b["late"] >= 0.7
        and b["disagreement"] is not None
        and b["disagreement"] <= 0.055
    )
    # Solo se informa la categoría si el cruce también está respaldado.
    direct = (
        hidden
        and b["time"] is not None
        and b["time"] >= 8
        and b["event"] >= 0.80
        and s["event"] >= 0.70
        and r["gapEnd"] <= -2
        and (
            not network
            or (n["event"] >= 0.75 and n["end"] >= 0.65 and n["point"] >= 7.5)
        )
    )
    trajectory = (
        min(h["cross"], h["end"]) >= 0.85
        and s["late"] >= 0.45
        and r["gapEnd"] <= -2.5
        and r["slopeEnd"] >= 0.30
        and (
            not network
            or (
                n["late"] >= 0.4
                and n["event"] >= 0.65
                and n["pairs"] >= 0.70
                and n["end"] >= 0.60
            )
        )
    )
    if (
        expand
        and covered
        and visible
        and aligned
        and (direct or trajectory)
        and (not prior or prior["side"] == 1 or prior["t"] >= 7)
    ):
        return dict(
            side=1, t=None, at=r["origin"] + 9.9
        ), "prolongado óptico" if direct else "prolongado por trayectoria"
    if prior:
        if (
            optical
            and enough
            and n["loss"] > 0.30
            and (prior["side"] == 1 or prior["t"] >= 7)
            and (
                r["gapEnd"] > -2
                or (network and n["event"] < 0.7)
                or (hidden and b["time"] is None and s["event"] < 0.6)
            )
        ):
            return None, "pérdida y desacuerdo"
        if (
            prior["side"] == -1
            and hidden
            and covered
            and visible
            and b["time"] is not None
            and b["time"] < 8
            and (b["score"] or 0) >= 0.25
            and b["disagreement"] is not None
            and b["disagreement"] <= 0.05
            and abs(b["time"] - prior["t"]) <= 0.9
        ):
            return dict(
                prior, t=0.6 * prior["t"] + 0.4 * b["time"]
            ), "corrección de inicio"
        return prior, "lectura previa"
    if not covered:
        return None, "contacto incierto"
    if not visible:
        return None, "señal degradada"
    if not aligned:
        return None, "sin apoyo de la curva"
    return None, "cruce no confirmado"
