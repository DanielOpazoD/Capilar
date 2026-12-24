"""Política retrospectiva. Una sola película, sin etiquetas ni identificadores."""

from statistics import median
from politica514 import decide as previous, classify as frozen
from comun518 import predict
from freno506 import conflict

OMIT = dict(
    sinMalla="regional",
    sinRed517="network",
    sinVeto="veto",
    sinFreno="kinetic",
    soloNuevas="legacy",
    soloFuerte="partial",
    sinMargen="margin",
)


def classify(
    r,
    *,
    regional=True,
    partial=True,
    network=True,
    veto=True,
    kinetic=True,
    legacy=True,
    margin=True,
):
    if r["496"]:
        return r["496"], "se conserva 496"
    if not (r["valid"] and r["tracked"] and r["visible"]["supported"]):
        return None, "tejido insuficiente"
    if legacy and r["514R"]:
        return r["514R"], "ampliación de 514R"
    a, g, n, d, s = [r[k] for k in ("zones", "geo", "neural", "dual", "seq")]
    if regional and not a["confirmed"]:
        # Una malla parcial aún debe mostrar cierre tanto central como periférico.
        if not (
            partial
            and network
            and a.get("time") is not None
            and a["time"] >= 8
            and a["event"] >= 0.75
            and a.get("coreEnd") is not None
            and a.get("edgeEnd") is not None
            and max(a["coreEnd"], a["edgeEnd"], a["end"]) < 0.1
            and a["noise"] < 0.035
            and a["drop"] > 0
            and g["late"] >= 0.75
            and g["sustain"] >= 0.85
        ):
            return None, "centro y periferia sin corroboración"
    if (
        min(n["event"], d["event"], r["risk"]["event"]) < 0.80
        or min(s["event"], s["sustain"]) < 0.70
    ):
        return None, "llegada global dudosa"
    if network and min(g["event"], g["sustain"], g["arrived"]) < 0.75:
        return None, "llegada espacial dudosa"
    times = [n["point"], s["point"]]
    if network:
        times.append(g["point"])
    if regional:
        times.append(a["time"])
    if min(times) >= 8:
        if veto and r["common"]["veto"]:
            return None, "veto global"
        if margin and (
            d["point"] < 7.9
            or (regional and a["late"] < 0.70)
            or (network and g["late"] < 0.65)
            or s["late"] < 0.6
        ):
            return None, "margen tardío insuficiente"
        z = r["residual"]
        if kinetic and (
            not z.get("rate")
            or z["rate"] <= 0
            or not z.get("estimate")
            or conflict(z["rate"], z["estimate"])
            or max(n["pointSD"], n["beforeSD"]) > 0.20
        ):
            return None, "cinética o dispersión incompatible"
        return dict(
            side=1, t=None, at=r["origin"] + 9.9
        ), "recuperación tardía corroborada"
    times.append(d["point"])
    if max(times) < (7.5 if margin else 8) and max(times) - min(times) <= 0.65:
        return dict(
            side=-1, t=median(times), at=r["origin"] + 9.9
        ), "cruces concordantes"
    return None, "desacuerdo de tiempos o frontera incierta"


def decide(r, diagnostics=False):
    previous(r)
    r["514R"] = frozen(r, revision=False)[0]
    r["common"] = predict(r)
    r["520"], r["reason520"] = classify(r)
    if diagnostics:
        for k, flag in OMIT.items():
            r[k] = classify(r, **{flag: False})[0]
    return r
