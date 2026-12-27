"""Separar probabilidad de cruce, ubicación temporal y posibilidad de observarlo."""


def decide(old, m, f, last, a, q, info=True, vote=True, focus=True):
    v = old["referencia"]
    ref = old["anterior"]
    near = a["near"] if focus else a["event"]
    strength = q["info"] if info else 1.0
    coherent = not vote or (
        q["support"] > 0.25
        and q["postVote"] > 0.52
        and min(q["central"], q["outer"]) > 0
    )
    clock = a["before"]
    if focus:
        w = min(0.55, a["nearMass"]) * min(1.0, max(0.0, (a["median"] - 6.25) / 0.75))
        clock = (1 - w) * clock + w * a["nearTime"]
    audit = {k: a[k] for k in ("P0", "Ps", "Pshort", "Plong", "spread", "near")}
    audit.update(q)
    audit.update(clock=clock)

    def result(value, why):
        audit["flag"] = why
        return value, why, audit

    if not m["valid"]:
        return result(v, "sin seguimiento")
    if v and v["side"] == 1:
        if a["event"] > 0.75 and a["p8"] > 0.55 and near > 0.6:
            return result(v, "prolongado respaldado")
        return result(None, "prolongación dudosa")
    if (
        a["event"] > 0.92
        and a["p8"] > 0.80
        and a["at8"] < 0.25
        and a["Plong"] > 0.60
        and a["ended"] > 0.75
        and last["event"] > 0.8
        and last["p8"] > 0.70
        and near > 0.95
        and strength > 0.70
        and coherent
    ):
        return result(
            {"t": None, "side": 1, "at": m["start"] + 9.9}, "prolongado recuperado"
        )
    if v and v["side"] == -1:
        if (
            not ref
            and last["p8"] > 0.15
            and a["event"] < 0.95
            and (not coherent or last["event"] < 0.90)
        ):
            return result(None, "sin corroboración")
        if a["event"] < 0.55 or a["p8"] > 0.65 or near < 0.45:
            return result(None, "cruce en duda")
        if v["t"] < 5:
            return result(v, "rápido heredado")
        # Interpolar gradualmente al especialista, evitando que todos los tiempos
        # de una recuperación rápida sean arrastrados a la franja del ensayo.
        gate = min(1.0, max(0.0, (v["t"] - 6.0) / 0.65))
        prior = v["t"]
        if ref and ref["side"] == -1 and abs(ref["t"] - prior) < 1:
            prior = 0.5 * prior + 0.5 * ref["t"]
        estimate = 0.45 * prior + 0.55 * clock
        return result(
            dict(v, t=(1 - gate) * v["t"] + gate * estimate), "reloj integrado"
        )
    if strength < 0.7:
        return result(None, "baja separabilidad")
    if vote and q["support"] > 0.25 and not coherent:
        return result(None, "cambio regional incierto")
    if (
        a["event"] > 0.95
        and a["ended"] > 0.82
        and near > 0.95
        and a["Pshort"] > 0.60
        and a["p8"] < 0.30
        and last["event"] > 0.82
        and last["p8"] < 0.35
        and a["spread"] < 0.35
        and a["median"] >= 6.75
        and 5 <= clock < 8
        and f["drop_min"] > 0.01
    ):
        return result(
            {"side": -1, "t": clock, "at": m["start"] + 9.9}, "rescate regional"
        )
    return result(
        None, "detención plausible" if min(a["event"], near) < 0.75 else "lado incierto"
    )
