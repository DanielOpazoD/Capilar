"""El ajuste de trayectorias contrasta la decisión. El reloj condicional fija la cifra."""


def decide(v, last, m, p, e, f, a, physics=True):
    if not m["valid"]:
        return v, "sin seguimiento"
    curve = a["trajectory"]
    t = a["before"]
    if v:
        if not last or last["side"] != v["side"]:
            return None, "discrepancia entre lectores"
        if a["event"] < 0.60 or a["ended"] < 0.5 or (physics and curve["cross"] < 0.20):
            return None, "final sin respaldo"
        if v["side"] != -1:
            if a["event"] < 0.7 or a["ended"] < 0.65:
                return None, "categoría sin confirmación"
            return v, "categoría heredada"
        if a["p8"] >= 0.7 or (
            a["double"] >= 0.5 and m["quality"] <= 0.05 and a["p8"] >= 0.2
        ):
            return None, "lado incierto"
        if not 0 < t < 8 or max(v["t"], t) < 5:
            return v, "tiempo heredado"
        return dict(v, t=0.15 * v["t"] + 0.85 * t), "tiempo reconstruido"
    if (
        last
        and last["side"] == -1
        and a["p8"] < 0.25
        and a["event"] >= 0.8
        and a["ended"] >= 0.7
        and (not physics or curve["cross"] >= 0.5)
        and 5 <= t < 8
    ):
        return {
            "t": 0.85 * t + 0.15 * last["t"],
            "side": -1,
            "at": m["start"] + 9.9,
        }, "respaldo de 388"
    if last and last["side"] != -1:
        return None, "discrepancia entre lectores"
    if (
        m["coherence"] < 0.35
        or m["rank"] < 0.5
        or m["quality"] < 0.08
        or p["codec"] is None
        or p["loss"]
    ):
        return None, "tejido sin respaldo"
    if (
        (physics and curve["cross"] < 0.55)
        or a["end"] >= 0.1
        or a["ended"] < 0.8
        or a["event"] < 0.92
    ):
        return None, "detención plausible"
    if a["p8"] >= 0.15 or not 5 <= t < 8:
        return None, "fuera del intervalo de rescate"
    if e["upper"] > 0.1:
        return None, "señal débil"
    return {"t": t, "side": -1, "at": m["start"] + 9.9}, "cruce nuevo"
