"""Comprobar el cruce y elegir categoría antes de condicionar el tiempo."""


def decide(old, m, f, prev, q, a, rival, check=True, timing=True):
    current = old["prev406"]
    full = a["median"]
    clock = 0.8 * full + 0.2 * prev["median"]
    late = 0.55 * a["p8"] + 0.25 * a["Plong"] + 0.20 * prev["p8"]
    audit = {"rival": rival, "timeFull": full, "pooled": clock, "lateRisk": late}

    def result(output, why):
        return output, why, audit

    if not m["valid"]:
        return result(None, "sin seguimiento")
    if check and rival <= (0.45 if current else 0.8):
        return result(None, "detención compatible")
    if current:
        if a["event"] <= 0.60 or a["ended"] <= 0.55:
            return result(None, "cruce heredado sin respaldo")
    else:
        if a["event"] <= 0.95 or a["ended"] <= 0.86:
            return result(None, "cruce no confirmado")
        if prev["event"] <= 0.80 or q["info"] <= 0.62 or a["spread"] >= 0.45:
            return result(None, "desacuerdo entre lecturas")
    confirm = m["start"] + 9.9
    if (late >= 0.65 and full >= 8 and a["at8"] < 0.4 and a["Plong"] > 0.55) or (
        current and current["side"] == 1 and late > 0.36
    ):
        return result({"side": 1, "at": confirm, "t": None}, "prolongado")
    if current:
        if current["side"] != -1 or late >= 0.50:
            return result(None, "lado incierto")
        # Preservar la medición previa cuando supera el contraste de recuperación.
        return result(
            {"side": -1, "at": confirm, "t": current["t"]}, "cifra corroborada"
        )
    if late >= 0.35 or full >= 8 or a["Pshort"] <= 0.55:
        return result(None, "lado incierto")
    estimate = 0.6 * prev["before"] + 0.4 * clock if timing else a["before"]
    if not 0 < estimate < 8:
        return result(None, "tiempo fuera de rango")
    return result({"side": -1, "at": confirm, "t": estimate}, "cifra recuperada")
