"""El seguimiento y la confirmación de llegada preceden al análisis de prolongación."""


def classify(r, *, reopen=True, correct=True, optical=True, neural=True, timing=True):
    p = r["496"]
    if not r["valid"] or not r["tracked"]:
        return p, "sin revisión por seguimiento"
    if p and p["side"] == 1:
        return p, "aviso conservado"
    z, n, d = r["residual"], r["neural"], r["risk"]

    def late(why):
        return dict(side=1, t=None, at=r["origin"] + 9.9), why

    raw = r["local"].get("observed8")
    sustained = z["side"] == 1
    agree = not neural or n["point"] >= 7.95
    if not p:
        if not reopen:
            return None, "sin ampliar"
        if d["event"] < 0.85 or (
            neural and (n["event"] < 0.85 or n["errorEvent"] < 0.75)
        ):
            return None, "llegada sin corroborar"
        if not agree:
            return None, "la red cuestiona la prolongación"
        if not optical or sustained:
            return late("recuperación tardía confirmada")
        # El intervalo óptico puede contener las ocho. Exigir corroboración regional,
        # continuidad de la pendiente y una estimación temporal que lo sobrepase.
        if (
            z["reason"] == "frontera ambigua"
            and z["event"] >= 0.8
            and z["late"] >= 0.40
            and raw is not None
            and raw >= 0.095
            and r["stability"]["crossing"] >= 8
            and (not neural or n["point"] >= 8 and n["late"] >= 0.50)
        ):
            return late("confirmación regional y red temporal")
        return None, "cierre óptico incierto"
    t = p["t"]
    if correct and t >= 7.25 and agree:
        if optical and sustained:
            return late("persistía el déficit local")
        if (
            t >= 7.5
            and (
                not neural
                or n["point"] >= 8
                and n["late"] >= 0.45
                and n["event"] >= 0.90
            )
            and (
                not optical
                or z["late"] is not None
                and z["late"] >= 0.4
                and raw is not None
                and raw >= 0.095
                and z["event"] >= 0.65
            )
        ):
            return late("cifra temprana contradicha")
    if (
        timing
        and neural
        and 6.5 <= t <= 7.55
        and d["event"] >= 0.70
        and n["event"] >= 0.8
        and (not optical or z["event"] is not None and z["event"] >= 0.65)
        and n["point"] - t >= 0.35
        and n["point"] >= 7.5
        and n["late"] >= 0.25
        and r["dual"]["point"] >= 7.4
    ):
        return dict(
            p, t=t + min(0.4, 0.5 * (n["point"] - t)), at=r["origin"] + 9.9
        ), "corrección parcial del adelanto"
    return p, "cifra conservada"


OMIT = dict(
    sinApertura="reopen",
    sinCorreccion="correct",
    sinResidual="optical",
    sinRed="neural",
    sinAjuste="timing",
)


def decide(r, diagnostics=False):
    from residual498 import predict

    r["residual"] = predict(r)
    r["502"], r["reason502"] = classify(r)
    if diagnostics:
        for key, flag in OMIT.items():
            r[key] = classify(r, **{flag: False})[0]
        p = r["496"]
        r["soloRetraso"] = (
            dict(t=None, side=1, at=r["origin"] + 9.9)
            if p and (p["t"] or 0) >= 7.5
            else p
        )
    return r
