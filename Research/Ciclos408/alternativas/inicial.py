"""Lectura retrospectiva. Una decisión por archivo, sin información del simulador."""


def decide(old, m, f, prev, q, a, rival, check=True, timing=True):
    current = old["prev406"]
    support = bool(current)
    # Mediana de la distribución completa, con un segundo reloj entrenado en 402.
    full = a["median"]
    baseline = prev["median"]
    clock = 0.80 * full + 0.20 * baseline
    late = 0.55 * a["p8"] + 0.25 * a["Plong"] + 0.20 * prev["p8"]
    audit = {"rival": rival, "timeFull": full, "pooled": clock, "lateRisk": late}

    def result(output, why):
        return output, why, audit

    if not m["valid"]:
        return result(None, "sin seguimiento")
    if check and rival < (0.50 if support else 0.80):
        return result(None, "detención compatible")
    if min(a["event"], a["near"]) < (0.86 if support else 0.975) or a["ended"] < (
        0.70 if support else 0.87
    ):
        return result(None, "cruce no confirmado")
    if not support and (prev["event"] < 0.83 or a["spread"] > 0.45 or q["info"] < 0.55):
        return result(None, "desacuerdo entre lecturas")
    # La categoría procede de la distribución completa, no de un reloj truncado a ocho.
    confirm = m["start"] + 9.9
    if late >= 0.65 and full >= 8 and a["at8"] < 0.4 and a["Plong"] > 0.55:
        return result({"side": 1, "at": confirm, "t": None}, "prolongado")
    if late > 0.25 or full >= 8 or a["Pshort"] < 0.65:
        return result(None, "lado incierto")
    if current and current["side"] == -1:
        estimate = 0.82 * clock + 0.18 * current["t"] if timing else current["t"]
        label = "cifra revisada"
    else:
        estimate = clock if timing else a["before"]
        label = "cifra recuperada"
    if not 0 < estimate < 8:
        return result(None, "tiempo fuera de rango")
    return result({"side": -1, "at": confirm, "t": estimate}, label)
