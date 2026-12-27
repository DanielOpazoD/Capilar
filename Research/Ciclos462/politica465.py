"""Reglas para una sola película. Los metadatos de simulación no son entradas."""

from statistics import median

INPUTS = (
    "valid",
    "origin",
    "448",
    "454",
    "460",
    "460R",
    "center",
    "deep",
    "gpu",
    "net",
    "new",
    "shape",
    "quality",
    "lost434",
    "gapEnd",
    "gap8",
    "before435",
    "opt",
)


def evidence(r, center=True, rest=True, network=True):
    c = r["center"]
    u = c["rest"]
    h = r["deep"] if network else r["gpu"]
    anatomy = not center or (
        c["score"] is not None
        and c["score"] >= 0.45
        and c["support"] >= 0.65
        and c["drift"] <= 5
    )
    available = (
        rest and anatomy and (u["score"] or 0) >= 0.6 and (u["strength"] or 0) >= 7
    )
    visible = available and u["time"] is not None
    clear = available and u["end"] < 0.08 and visible and u["time"] < 8.25
    damage = network and (
        h["ambiguity"] > 0.50 or h["error"] > 0.08 or h["loss"] > 0.25
    )
    return h, anatomy, available, visible, clear, damage


def reader(
    row, center=True, rest=True, network=True, protect=True, expand=True, adjust=True
):
    if not row["valid"]:
        return None, "sin referencia inicial"
    r = {k: row[k] for k in INPUTS}
    h, anatomy, available, visible, clear, damage = evidence(r, center, rest, network)
    u = r["center"]["rest"]
    g = r["gpu"]
    old = r["460"]
    alt = r["454"]
    prior = r["460R"] if protect else old
    if prior and prior["side"] == 1:
        return prior, "categoría previa"
    if prior:
        if protect:
            if not alt and (
                damage
                or h["cross"] < 0.60
                or (available and (u["end"] > 0.10 or visible and u["time"] > 8.5))
            ):
                return None, "desacuerdo en la frontera"
            if damage and not anatomy and h["cross"] < 0.90:
                return None, "compresión y registro débiles"
        t = prior["t"]
        source = "cifra previa"
    else:
        if not expand or old:
            return None, "sin ampliación"
        if not anatomy:
            return None, "identidad incierta"
        if damage:
            return None, "contraste degradado"
        if r["quality"] < 0.1 or r["lost434"] > 0.2 or r["gapEnd"] >= -1.5:
            return None, "trayectoria incierta"
        floor = min(h["cross"], h["end"], g["cross"], r["net"]["cross"])
        if alt and alt["side"] == -1 and (not available or clear) and floor >= 0.82:
            t = alt["t"]
            source = "rescate 454"
        elif (
            clear and floor >= 0.76 and h["gain"] >= 0.6 and r["shape"]["event"] >= 0.65
        ):
            t = median([h["point"], g["point"], u["time"] - 0.25])
            if abs(t - u["time"] + 0.25) > 1.0:
                return None, "tiempos incompatibles"
            source = "rescate de color"
        elif (
            not available
            and floor >= 0.92
            and h["gain"] > 0.85
            and r["shape"]["event"] > 0.92
        ):
            t = median([g["point"], h["point"], r["before435"]])
            source = "rescate por consenso"
        else:
            return None, "cruce sin corroborar"
        if not 4.5 <= t < 7.85 or h["late"] > 0.5 or (visible and u["time"] > 7.9):
            return None, "lado incierto"
    if adjust:
        if network and h["cross"] >= 0.75 and not damage:
            t += 0.45 * max(-0.60, min(0.60, h["median"] - t))
        if visible and 0.0 < u["time"] and abs(u["time"] - 0.25 - t) < 1.25:
            t += 0.3 * max(-0.65, min(0.65, u["time"] - 0.25 - t))
    if not 0 < t < 8:
        return prior, "límite de cifra"
    at = max((prior or alt or {}).get("at", 0), r["origin"] + 9.9)
    return dict(side=-1, t=t, at=at), source
