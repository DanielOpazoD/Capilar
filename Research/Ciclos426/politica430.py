"""Decidir el cruce y estimar su tiempo en pasos distintos sin ver el desenlace."""

from reloj429 import estimate


def limit(x, band):
    return min(band, max(-band, x))


def decide(
    prior,
    m,
    prev,
    q,
    a,
    rival,
    loss,
    shared,
    b,
    fixed,
    context,
    expert=True,
    anchor=True,
    override=None,
):
    # b es un brazo o el conjunto GPU. Solo a y prev provienen de generaciones antiguas.
    old = prior["prev424"]
    report = {
        "rival": float(rival),
        "loss417": float(loss),
        "shared423": float(shared),
        "fijo426": fixed,
        "timeFull": b["median"],
        "cross429": None,
        "lateRisk": None,
        "agreement": None,
        "pooled": None,
        "specialistVeto": None,
    }

    def result(output, reason):
        return output, reason, report

    if not m["valid"]:
        return result(None, "sin seguimiento")
    confirm = m["start"] + 9.90
    score = context["cross"] if expert else a["event"]
    evidence = (
        0.45 * b["weakEvent"] + 0.20 * a["weakEvent"] + 0.20 * score + 0.15 * shared
    )
    late = 0.5 * b["p8"] + 0.25 * a["p8"] + 0.25 * prev["p8"]
    report.update(
        cross429=context["cross"],
        lateRisk=late,
        agreement=evidence,
        specialistVeto=int(context["veto"]),
    )
    if expert and context["veto"]:
        return result(None, "contradicción óptica")
    if old and old["side"] == 1:
        return result(old, "prolongado previo")
    if old and b["event"] < 0.35 and b["gapEnd"] > 0:
        return result(None, "déficit persistente")
    if old:
        t = old["t"]
        reason = "tiempo corroborado"
        if expert and context["time"] is not None:
            t = context["time"]
            reason = "corrección rápida"
    elif expert and context["rescue"] and b["weakEvent"] > 0.55:
        t = context["time"]
        reason = "rápido recuperado"
    else:
        if (
            b["weakEvent"] < 0.75
            or a["weakEvent"] < 0.75
            or b["gapEnd"] + b["gapSD"] > -1
            or q["info"] < 0.60
            or loss > 0.30
        ):
            return result(None, "posible detención")
        if (
            late > 0.75
            and evidence > 0.86
            and min(a["median"], b["median"]) > 8
            and b["gap8"] > 0.5
            and m["clock"] >= 7.75
            and m["quality"] >= 0.25
        ):
            return result(
                {"t": None, "side": 1, "at": confirm}, "prolongado corroborado"
            )
        if late > 0.25 or max(a["median"], b["median"]) >= 8:
            return result(None, "lado incierto")
        if expert and context["extra"]:
            t = context["time"]
            reason = "rescate óptico"
        elif (
            evidence > 0.75
            and b["zoneVote"] > 0.45
            and max(a["p8"], b["p8"]) < 0.15
            and m["quality"] >= 0.35
            and b["gapEnd"] + b["gapSD"] < -1.5
        ):
            t = 0.50 * b["before"] + 0.25 * a["before"] + 0.25 * prev["before"]
            reason = "recuperación entre compresiones"
        else:
            return result(None, "evidencia insuficiente")
    if t >= 5.8:
        aux = estimate(m, prev, a, fixed, anchor) if override is None else override
        report["pooled"] = aux
        # La corrección está acotada y no autoriza un cambio de lado.
        corrected = (
            t
            + 0.15 * limit(aux - t, 0.75)
            + 0.20 * limit(b["before"] - t, 0.75)
            + 0.15 * limit(b["median"] - t, 0.75)
        )
        if 0 < corrected < 8:
            t = corrected
    if not 0 < t < 8:
        return result(None, "lado incierto")
    return result({"side": -1, "at": confirm, "t": float(t)}, reason)
