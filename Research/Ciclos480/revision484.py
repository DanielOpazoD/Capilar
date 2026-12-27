"""Revisión exploratoria después de examen y réplica. Reservar la extensión."""

from politica484 import reader


def revised(r):
    if not r["valid"]:
        return None, "sin referencia inicial"
    p = r["478R"]
    n, h, m = r["boundary"], r["deep"], r["long"]
    a, why = reader(r)
    if p is None:
        # Se admiten únicamente aperturas puntuales con acuerdo de los relojes
        # espaciales y temporales. Las nuevas categorías largas se retiran.
        if (
            a
            and a["side"] == -1
            and n["event"] >= 0.98
            and n["end"] >= 0.85
            and n["late"] <= 0.4
            and h["late"] <= 0.30
            and r["gapEnd"] <= -2.5
        ):
            return a, "nueva cifra con acuerdo"
        return None, "sin consenso para ampliar"
    if max(n["event"], m["event"]) < 0.65:
        return None, "dos motores dudan del cruce"
    if p["side"] == 1:
        if max(n["late"], h["late"]) < 0.40:
            return None, "dos motores dudan de la prolongación"
        if r["occlusion"]["time"] is None and (r["occlusion"]["end"] or 0) > 0.12:
            return None, "déficit regional persistente"
        return p, "prolongado previo"
    if n["late"] >= 0.60 and n["point"] >= 8 and n["event"] >= 0.75:
        return None, "la red cuestiona la cifra"
    if a and a["side"] == -1:
        return a, why
    # Una región aislada no basta para retirar una cifra.
    if why == "cifra sensible a compresión":
        return None, why
    return p, "se conserva la cifra"
