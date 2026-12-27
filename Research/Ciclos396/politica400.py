"""Separa la evidencia del evento, la categoría y el tiempo puntual."""

from politica394 import decide as previous


def decide(old, m, p, e, f, prior, a, sup, quality=True, side=True, expert=True):
    v = old["referencia"]
    support, zones = sup
    clock = a["before"]
    if expert:
        w = 0.65 * a["double"]
        clock = (1 - w) * clock + w * a["twoClock"]
    audit = {k: a[k] for k in ("P0", "Ps", "Pshort", "Plong")}
    audit.update(qsupport=support, qzones=zones, clock=clock, flag="sin revisión")

    def result(value, reason):
        audit["flag"] = reason
        return value, reason, audit

    if not m["valid"]:
        return result(v, "sin seguimiento")
    # Las dos redes observan el mismo video. No multiplicar sus probabilidades.
    short = a["Pshort"] if side else a["event"] * (1 - a["p8"])
    late = a["Plong"] if side else a["event"] * a["p8"]
    # Evidencia a ambos lados de 8 s y de que el episodio realmente termina.
    crossed_late = (
        late >= 0.60
        and a["event"] >= 0.90
        and a["ended"] >= 0.75
        and a["p8"] >= 0.80
        and a["at8"] <= 0.25
        and prior["event"] >= 0.75
        and prior["p8"] >= 0.70
    )
    inherited = (
        v
        and v["side"] == 1
        and late >= 0.50
        and a["event"] >= 0.70
        and a["p8"] >= 0.75
        and a["at8"] <= 0.25
    )
    if crossed_late or inherited:
        return result(
            {"side": 1, "t": None, "at": m["start"] + 9.9},
            "prolongado con respaldo" if inherited else "prolongado recuperado",
        )
    if v and v["side"] != -1:
        return result(None, "categoría sin confirmar")
    regional = quality and support >= 0.45 and zones >= 7 / 13 and f["drop_min"] > 0.02
    rescued = False
    if not v and regional and m["quality"] < 0.08 and prior["p8"] < 0.15:
        v, _ = previous(
            old["anterior"], old["ultima"], dict(m, quality=0.08), p, e, f, prior
        )
        rescued = bool(v)
    if v:
        if short < 0.25 or a["event"] < 0.50 or a["p8"] > 0.60:
            return result(None, "cruce incierto")
        if rescued and (a["p8"] > 0.30 or short < 0.60):
            return result(None, "respaldo regional ambiguo")
        if quality and support < 0.20 and f["drop_min"] < 0.005 and a["double"] > 0.5:
            return result(None, "contraste regional insuficiente")
        if v["t"] < 5:
            return result(v, "rápido heredado")
        # Mayor peso del reloj nuevo si la curva tiene dos velocidades.
        w = 0.6 if a["double"] >= 0.50 else 0.1
        return result(
            dict(v, t=(1 - w) * v["t"] + w * clock),
            "soporte regional" if rescued else "reloj combinado",
        )
    if not (regional or m["quality"] >= 0.08):
        return result(None, "tejido sin respaldo")
    # Apertura adicional solo si concuerdan reloj, estado y verificación óptica.
    if (
        short >= 0.85
        and a["event"] >= 0.90
        and a["ended"] >= 0.85
        and a["p8"] < 0.20
        and prior["event"] >= 0.90
        and prior["p8"] < 0.20
        and 5 <= clock < 8
        and f["drop_min"] > 0.01
        and p["codec"] is not None
        and not p["loss"]
    ):
        return result(
            {
                "side": -1,
                "t": 0.3 * prior["before"] + 0.7 * clock,
                "at": m["start"] + 9.9,
            },
            "cruce recuperado",
        )
    return result(None, "detención plausible" if a["event"] < 0.80 else "lado incierto")
