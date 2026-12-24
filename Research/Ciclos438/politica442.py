"""Decisión de una toma. Las alertas de deterioro se refieren al ajuste condicional."""


def reader(
    baseline,
    m,
    b,
    g,
    space,
    h,
    shared,
    loss,
    net,
    obs,
    first,
    alt,
    observer=True,
    adjust=True,
):
    if not m["valid"]:
        return None, "sin seguimiento"
    if baseline:
        if baseline["side"] == 1:
            return baseline, "prolongado previo"
        if observer and obs["cross"] < 0.25:
            return None, "contradicción visual"
        t = baseline["t"]
        if adjust and t >= 6.6 and net["harm"] > net["gain"]:
            # Si la corrección al reloj corto es arriesgada, contrastar con el no condicionado.
            proposal = t + 0.75 * max(-0.45, min(0.45, h["time"] - t))
            if 0 < proposal < 8:
                return dict(baseline, t=float(proposal)), "reloj sin condicionamiento"
        return baseline, "lectura conservada"
    if m["quality"] < 0.15 or space["lost"] >= 0.20:
        return None, "calidad insuficiente"
    at = m["start"] + 9.90
    if (
        net["late"] > 0.75
        and g["late"] > 0.65
        and h["late"] > 0.70
        and b["median"] >= 8.10
        and net["cross"] > 0.70
        and g["cross"] > 0.70
        and space["cross"] > 0.80
        and b["gapEnd"] < -2
        and space["lost"] < 0.15
        and (not observer or obs["cross"] > 0.75)
    ):
        return {"side": 1, "at": at, "t": None}, "prolongado corroborado"
    t = h["before"]
    if (
        not 6 <= t < 8
        or b["median"] >= 8
        or net["late"] >= 0.20
        or g["late"] >= 0.20
        or h["late"] >= 0.25
    ):
        return None, "fuera de la ventana de rescate"
    if (
        loss >= 0.30
        or b["gapEnd"] >= -1.5
        or space["cross"] <= 0.55
        or min(net["cross"], g["cross"]) <= 0.75
        or net["margin"] <= 0
        or net["last"] <= 0
    ):
        return None, "posible detención"
    if observer and (obs["cross"] <= 0.80 or abs(t - obs["time"]) >= 0.35):
        return None, "observador discordante"
    return {"side": -1, "t": float(t), "at": at}, "recuperación corroborada"
