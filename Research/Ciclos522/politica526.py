"""Una sola película. Ampliar únicamente abstenciones corroboradas."""

import statistics
from freno506 import conflict

OMIT = {
    "sinRed": "new",
    "sinGrupos": "groups",
    "sinFiabilidad": "trust",
    "sinMargen": "margin",
    "sinFreno": "kinetic",
}


def support(z, red):
    # Una celda no ajustable o invisible en todo el prefijo no aporta confianza.
    return sum(
        p
        for t, p, w in zip(z["times"], red["trust"], red["weights"], strict=True)
        if t is not None and w > 0
    )


def classify(r, *, new=True, groups=True, trust=True, margin=True, kinetic=True):
    if r["496"]:
        return r["496"], "se conserva 496"
    if not (r["valid"] and r["tracked"] and r["visible"]["supported"]):
        return None, "sin tejido estable"
    z, d, n, s, g, y = [r[k] for k in ("zones", "dual", "neural", "seq", "geo", "red")]
    if (
        not z.get("time")
        or z.get("end") is None
        or z.get("coreEnd") is None
        or z.get("edgeEnd") is None
    ):
        return None, "falta centro o periferia"
    if new and trust and support(z, y) < 10:
        return None, "poca superficie fiable"
    if (
        max(z["coreEnd"], z["edgeEnd"], z["end"]) >= 0.10
        or z["event"] < 0.78
        or z["noise"] > 0.035
        or z["drop"] <= 0
    ):
        return None, "cierre óptico incierto"
    if (
        min(n["event"], d["event"], r["risk"]["event"]) < 0.80
        or min(s["sustain"], g["sustain"]) < 0.70
    ):
        return None, "discordancia de llegada"
    if new and min(y["sustain"], y["arrived"], y["event"]) < 0.80:
        return None, "recuperación sin confirmar"
    times = [p[0] for p in r["patches"] if p[0] is not None and p[2] is not None]
    if groups and (
        len(times) < 3
        or max(times) - min(times) > 0.55
        or statistics.median(p[1] for p in r["patches"]) < 0.75
    ):
        return None, "dependencia de una región"
    clocks = [n["point"], g["point"], s["point"]]
    if new:
        clocks.append(y["point"])
    area = [z["time"]] + (times if groups else [])
    if min(area) >= (8.25 if margin else 8) and min(clocks) >= 8:
        # Exigir cierres corroborados al retirar cada una de las cuatro regiones
        # antes de aceptar el margen reducido de la red.
        stable = groups and all(p[3] for p in r["patches"]) and z["confirmed"]
        if margin and (
            d["point"] < 7.90
            or min(s["late"], g["late"]) < 0.60
            or (new and y["late"] < (0.65 if stable else 0.70))
        ):
            return None, "lado tardío ambiguo"
        k = r["residual"]
        # La velocidad monoexponencial es una aproximación. El acuerdo muy
        # tardío admite una trayectoria distinta, siempre con la señal cruda.
        strong = (
            new
            and d["point"] >= 8.25
            and min(area) >= 8.65
            and min(s["late"], g["late"], y["late"]) >= 0.80
            and z["event"] >= 0.90
        )
        if kinetic and (
            not k.get("rate")
            or k["rate"] <= 0
            or not k.get("estimate")
            or (not strong and conflict(k["rate"], k["estimate"]))
            or max(n["pointSD"], n["beforeSD"]) > 0.20
        ):
            return None, "cinética incompatible"
        return dict(side=1, t=None, at=r["origin"] + 9.9), "cierre tardío corroborado"
    early = [*clocks, d["point"], *area]
    if (
        max(early) < (7.5 if margin else 8)
        and max(early) - min(early) < 0.70
        and z["confirmed"]
    ):
        return dict(
            side=-1, t=statistics.median(clocks + [z["time"]]), at=r["origin"] + 9.9
        ), "tiempo corroborado"
    return None, "frontera incierta"


def decide(r, diagnostics=False):
    r["526"], r["reason526"] = classify(r)
    if diagnostics:
        for k, flag in OMIT.items():
            r[k] = classify(r, **{flag: False})[0]
    return r
