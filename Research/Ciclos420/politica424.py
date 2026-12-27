"""Política retrospectiva de una toma, con tiempo y evidencia de cruce separados."""

from mezcla420 import infer


def decide(
    old, m, prev, q, a, rival, loss, shared, expert=True, anchor=True, precomputed=None
):
    prior = old["prev418"]
    full = a["median"]
    audit = {
        "rival": rival,
        "loss417": loss,
        "shared423": shared,
        "timeFull": full,
        "lateRisk": None,
        "pooled": None,
        "agreement": None,
    }

    def result(out, reason):
        return out, reason, audit

    if not m["valid"]:
        return result(None, "sin seguimiento")
    blend = precomputed if precomputed is not None else infer(m, prev, a, q, prior)
    if not anchor:
        blend = a["before"]
    zone = a["zoneVote"] if a["zoneVote"] is not None else a["event"]
    event = (
        0.35 * a["weakEvent"]
        + 0.25 * prev["event"]
        + 0.20 * rival
        + 0.20 * (shared if expert else a["event"])
    )
    late = 0.40 * a["p8"] + 0.2 * a["Plong"] + 0.40 * prev["p8"]
    audit.update(agreement=event, lateRisk=late, pooled=blend)
    confirm = m["start"] + 9.90
    if prior:
        if expert and shared < 0.40 and event < 0.70 and a["weakEvent"] < 0.65:
            return result(None, "alarma compartida")
        if prior["side"] == 1:
            return result(
                {"side": 1, "at": confirm, "t": None}, "prolongado corroborado"
            )
        t = prior["t"]
        estimate = 0.50 * t + 0.50 * blend if anchor else t
        if estimate >= 8:
            estimate = t
        reason = "reloj corroborado"
    else:
        extended = (
            event >= 0.87
            and a["weakEvent"] >= 0.86
            and min(prev["event"], rival) >= 0.72
            and zone >= 0.62
        )
        if not extended and (
            a["weakEvent"] < 0.80
            or prev["event"] < 0.78
            or rival < 0.66
            or event < 0.70
        ):
            return result(None, "posible detención")
        if a["anchorSD"] > 0.50 or q["info"] < 0.70 or loss > 0.30 or zone < 0.50:
            return result(None, "evidencia espacial insuficiente")
        if a["gapEnd"] + a["gapSD"] > -1:
            return result(None, "déficit residual")
        if (
            extended
            and late > 0.65
            and min(full, prev["median"]) >= 8
            and a["gap8"] > 0.4
            and m["t"] >= 7.7
        ):
            return result(
                {"side": 1, "at": confirm, "t": None}, "prolongado recuperado"
            )
        if late >= 0.30 or max(full, prev["median"]) >= 8:
            return result(None, "lado incierto")
        if m["quality"] < 0.35 or a["gapEnd"] + a["gapSD"] > -2:
            return result(None, "contraste insuficiente")
        estimate = 0.50 * blend + 0.25 * prev["before"] + 0.25 * a["before"]
        reason = "cifra recuperada"
    if not 0 < estimate < 8:
        return result(None, "lado incierto")
    return result({"side": -1, "t": estimate, "at": confirm}, reason)
