"""El tiempo, la existencia del cruce y su observabilidad son preguntas distintas."""

from contraste416 import assess


def decide(old, m, prev, q, a, rival, loss, optical=True, residual=True, external=None):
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
        "contrast": None,
        "sideScore": None,
        "shift": None,
        "evidence": None,
    }

    def result(output, why):
        return output, why, audit

    if not m["valid"]:
        return result(None, "sin seguimiento")
    use = residual and a["gapEnd"] is not None
    risk = loss if optical else 0.0
    if use:
        confidence, side, shift = (
            external if external is not None else assess(m, prev, q, a, rival, risk)
        )
        audit.update(contrast=confidence, sideScore=side, shift=shift)
        late = 0.8 * late + 0.2 * side
    else:
        confidence = a["event"]
        shift = 0.0
    evidence = (
        0.4 * confidence + 0.30 * a["event"] + 0.15 * prev["event"] + 0.15 * rival
    )
    audit.update(lateRisk=late, evidence=evidence)
    if current:
        if rival < 0.46 or evidence < 0.63 or a["ended"] < 0.55:
            return result(None, "cruce heredado sin respaldo")
    else:
        if rival < 0.72 or a["ended"] < 0.82 or prev["event"] < 0.75 or evidence < 0.89:
            return result(None, "detención compatible")
        if q["info"] < 0.60 or a["spread"] > 0.40:
            return result(None, "desacuerdo entre lecturas")
        if use and (a["gapEnd"] + 0.65 * a["gapSD"] > -0.55):
            return result(None, "residuo compatible con detención")
        if risk > 0.40 and evidence < 0.95:
            return result(None, "pérdida de señal")
    confirm = m["start"] + 9.9
    if (current and current["side"] == 1 and late > 0.35) or (
        late > 0.72 and clock >= 8 and a["at8"] < 0.40 and a["Plong"] > 0.55
    ):
        return result({"side": 1, "at": confirm, "t": None}, "prolongado")
    if (current and current["side"] != -1) or late >= (0.50 if current else 0.32):
        return result(None, "lado incierto")
    adjusted = full + min(0.55, max(-0.55, shift))
    if current:
        t = current["t"]
        estimate = t if t < 5 else 0.65 * t + 0.20 * a["before"] + 0.15 * adjusted
    else:
        estimate = 0.4 * prev["before"] + 0.30 * a["before"] + 0.30 * adjusted
    if not 0 < estimate < 8:
        return result(None, "tiempo fuera de rango")
    return result(
        {"side": -1, "at": confirm, "t": estimate},
        "cifra corroborada" if current else "cifra recuperada",
    )
