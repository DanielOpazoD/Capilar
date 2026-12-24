"""Decisión retrospectiva sobre una sola toma. Nunca recibe etiquetas ni su pareja."""


def decide(out, m, b, gpu, space, clock, shared, loss, area=True, specialist=True):
    if not m["valid"]:
        return None, "sin seguimiento"
    old = out["prev430"]
    if old and old["side"] == 1:
        return old, "prolongado previo"
    if area and space["lost"] > 0.20:
        return None, "pérdida de señal probable"
    if old:
        if specialist and old["t"] >= 6.6:
            # El reloj condicionado a <8 s adelanta las lecturas cercanas al corte.
            absolute = gpu["late"] > 0.15
            reference = clock["time" if absolute else "before"]
            t = old["t"] + 0.75 * max(-0.55, min(0.55, reference - old["t"]))
            if 0 < t < 8:
                return dict(
                    old, t=float(t)
                ), "reloj completo" if absolute else "reloj condicional"
        return old, "cifra previa"
    if not (
        gpu["cross"] > 0.88
        and gpu["joint"] > 0.30
        and b["weakEvent"] > 0.80
        and b["gapEnd"] < -2
        and m["quality"] >= 0.15
        and loss <= 0.30
    ):
        return None, "cruce insuficiente"
    if area and space["cross"] <= 0.75:
        return None, "sin apoyo espacial"
    if gpu["late"] >= 0.25 or (specialist and clock["late"] >= 0.25):
        return None, "lado incierto"
    t = clock["before"] if specialist else b["before"]
    if not (0 < t < 8 and 0 < b["median"] < 8 and abs(t - b["median"]) < 0.5):
        return None, "relojes discordantes"
    return {"t": float(t), "side": -1, "at": m["start"] + 9.90}, "cruce recuperado"
