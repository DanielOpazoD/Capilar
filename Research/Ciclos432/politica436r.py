"""Confirmación secundaria. La regresión de residuos solo puede corroborar un cambio."""

from ajustar436r import candidate


def decide(old, m, b, g, s, h, shared, loss):
    if not m["valid"]:
        return None, "sin seguimiento"
    if old:
        if old["side"] == 1 or old["t"] < 6.6:
            return old, "lectura conservada"
        guide = h["time"] if g["late"] > 0.15 else h["before"]
        if abs(guide - candidate(m, b, g, s, h)) >= 0.15 or s["lost"] > 0.2:
            return old, "corrección sin confirmar"
        proposal = old["t"] + 0.75 * max(-0.55, min(0.55, guide - old["t"]))
        if 0 < proposal < 8:
            return dict(old, t=float(proposal)), "corrección corroborada"
        return old, "lado conservado"
    if not (
        m["quality"] >= 0.15
        and loss <= 0.30
        and s["lost"] <= 0.20
        and g["cross"] > 0.88
        and g["joint"] > 0.40
        and b["weakEvent"] > 0.8
        and b["gapEnd"] < -2
    ):
        return None, "evidencia insuficiente"
    if s["cross"] <= 0.60 or (s["cross"] <= 0.75 and shared <= 0.50):
        return None, "sin corroboración"
    if g["late"] >= 0.25 or h["late"] >= 0.45:
        return None, "frontera incierta"
    t = h["before"]
    if not (0 < t < 8 and 0 < b["median"] < 8 and abs(t - b["median"]) < 0.5):
        return None, "tiempos discordantes"
    return {"t": float(t), "side": -1, "at": m["start"] + 9.90}, "recuperada"
