"""Revisión exploratoria. Preserva los relojes anteriores y corrobora la duración por separado."""


def revised(r):
    if not r["valid"]:
        return None, "sin referencia inicial"
    prior = r["472R"]
    h, s, n = r["deep"], r["spatial"], r["long"]
    a, b = r["contact"], r["hidden"]
    if prior and prior["side"] == 1:
        if (
            r["opt"] > 0.6
            and min(h["cross"], n["event"]) < 0.75
            and (a["score"] or 0) < 0.4
        ):
            return None, "categoría comprimida sin apoyo"
        return prior, "categoría previa"
    if prior and prior["t"] < 7:
        return prior, "cifra previa"
    if r["opt"] > 0.5 or n["support"] < 0.65 or n["loss"] is None or n["loss"] > 0.30:
        return prior, "calidad insuficiente para cambiar"
    if (
        min(h["cross"], h["end"]) < 0.8
        or n["event"] < 0.65
        or r["gapEnd"] > -2
        or r["slopeEnd"] < 0.30
    ):
        return prior, "sin confirmación de cruce"
    # Separar relojes de duración y de evento. La ausencia de contacto fiable
    # exige más evidencia en los tres relojes y una trayectoria final más clara.
    direct = (a["score"] or 0) >= 0.4 and a["distance"] <= 20 and (a["blanch"] or 0) > 4
    optical = (
        (b["time"] or 0) >= 8
        and b["disagreement"] is not None
        and b["disagreement"] <= 0.055
        and b["event"] >= 0.75
    )
    if direct and optical and min(h["late"], n["late"]) >= 0.2 and s["late"] >= 0.35:
        reason = "cruce regional tardío"
    elif (
        h["late"] >= 0.4
        and n["late"] >= 0.45
        and s["late"] >= 0.4
        and (b["late"] or 0) >= 0.6
        and b["disagreement"] is not None
        and b["disagreement"] <= 0.10
        and n["end"] >= 0.55
        and (
            direct
            or (
                (a["blanch"] or 0) > 4
                and r["gapEnd"] <= -3
                and min(h["late"], n["late"], s["late"]) >= 0.5
            )
        )
    ):
        reason = "consenso de duración"
    else:
        return prior, "duración sin corroborar"
    return dict(side=1, t=None, at=r["origin"] + 9.9), reason
