"""Reabrir solo si tanto el perfil óptico como la estimación de déficit respaldan el cruce."""


def decide(old, m, prev, q, a, rival, loss, optical=True, residual=True):
    current = old["prev412"]
    full = a["median"]
    clock = 0.5 * (full + prev["median"])
    late = 0.4 * a["p8"] + 0.2 * a["Plong"] + 0.4 * prev["p8"]
    audit = {
        "rival": rival,
        "loss417": loss,
        "timeFull": full,
        "pooled": clock,
        "lateRisk": late,
    }

    def result(output, why):
        return output, why, audit

    if not m["valid"]:
        return result(None, "sin seguimiento")
    use = residual and a["gapEnd"] is not None
    confirm = m["start"] + 9.9
    if current:
        if rival < 0.45 or (a["event"] < 0.6 and a["ended"] < 0.55):
            return result(None, "cruce heredado sin respaldo")
        if (
            optical
            and loss > 0.10
            and q["info"] < 0.70
            and max(a["event"], a["ended"]) < 0.85
        ):
            return result(None, "pérdida de señal y cruce débil")
        if current["side"] == 1:
            if late < 0.3:
                return result(None, "lado incierto")
            return result({"side": 1, "at": confirm, "t": None}, "prolongado")
        if late >= 0.60:
            return result(None, "lado incierto")
        t = current["t"]
        center = 0.5 * (a["before"] + prev["before"])
        if center - t > 1 and min(a["before"], prev["before"]) > t + 0.5:
            estimate = 0.20 * t + 0.80 * center
            reason = "revisión del tiempo temprano"
        else:
            estimate = t
            reason = "cifra corroborada"
    else:
        if (
            rival < 0.68
            or a["event"] < 0.85
            or a["ended"] < 0.82
            or prev["event"] < 0.80
        ):
            return result(None, "detención compatible")
        if q["info"] < 0.60 or a["spread"] > 0.40:
            return result(None, "desacuerdo entre lecturas")
        if (
            min(full, prev["median"]) >= 8
            and m["t"] >= 7.7
            and late >= 0.65
            and rival > 0.80
            and min(a["event"], prev["event"]) > 0.9
            and q["info"] > 0.75
            and (not optical or loss < 0.15)
            and (not use or (a["gap8"] > 0.45 and a["gapEnd"] + a["gapSD"] < -1))
        ):
            return result(
                {"side": 1, "at": confirm, "t": None}, "cruce tardío corroborado"
            )
        if m["quality"] < 0.25 or m["noise"] > 0.90 or m["step"] < 0.10:
            return result(None, "inestabilidad óptica")
        if optical and (loss > 0.30 or q["correction"] > 0.009):
            return result(None, "pérdida de señal")
        if use and a["gapEnd"] + a["gapSD"] > -2.5:
            return result(None, "residuo compatible con detención")
        if late >= 0.30 or full >= 8:
            return result(None, "lado incierto")
        estimate = 0.40 * prev["before"] + 0.35 * full + 0.25 * a["before"]
        reason = "cifra recuperada"
    if not 0 < estimate < 8:
        return result(None, "tiempo fuera de rango")
    return result({"side": -1, "at": confirm, "t": estimate}, reason)
