"""Combina los relojes solo con los datos de una única película."""

from statistics import median

from politica369 import eligible
from politica380 import evaluate as previous

ARMS = ("normal", "doble", "pares", "ambos", "conjunto")


def confirmed(m, p, e, u, b):
    # Exigir respaldo de dos generaciones. No son observaciones independientes.
    return (
        eligible(m, p)
        and m["optical"] >= -1
        and m["coherence"] >= 0.60
        and m["rank"] >= 0.55
        and e["upper"] <= 0.10
        and u["event"] >= 0.8
        and b["event"] >= 0.75
    )


def decide(v, prior, common, m, p, e, f, b, a, arm="conjunto"):
    if not m["valid"]:
        return v, "sin seguimiento"
    u, anchor = a[arm], b["conjunto"]
    timing = a["pares"] if arm == "conjunto" else u
    if not v:
        if (
            prior
            and prior["side"] == -1
            and max(u["p8"], anchor["p8"]) < 0.25
            and u["event"] >= 0.75
        ):
            if u["double"] < 0.5 or m["quality"] >= 0.1 or m["optical"] > 1:
                return prior, "confirmada por 382"
        if not confirmed(m, p, e, u, anchor):
            return None, "sin confirmación"
        if (
            min(u["p8"], anchor["p8"]) >= 0.70
            and min(u["event"], anchor["event"]) >= 0.90
            and e["pmin"] >= 0.60
            and f["joint"] >= 0.5
            and f["drop_min"] > 0.02
            and u["d8"] > 0.1
            and u["end"] < 0.1
        ):
            return {
                "side": 1,
                "t": None,
                "at": m["start"] + 9.9,
            }, "prolongado confirmado"
        if max(u["p8"], anchor["p8"]) >= 0.25:
            return None, "lado de 8 s incierto"
        if m["coherence"] < 0.80 and not (u["double"] < 0.5 and u["event"] >= 0.85):
            return None, "zonas discordantes"
        if u["double"] >= 0.5 and m["quality"] < 0.1:
            return None, "cinética compleja sin detalle"
        if u["best"] >= 8 or u["utility"] < 0.30:
            return None, "tiempo disperso"
        return {"side": -1, "t": u["before"], "at": m["start"] + 9.9}, "nueva cifra"
    if v["side"] != -1:
        return v, "previa"
    if prior is None:
        return None, "contradicción previa"
    if (
        not common
        and u["double"] >= 0.5
        and m["quality"] < 0.1
        and m["optical"] <= 1
        and max(prior["t"], u["before"]) >= 5
    ):
        return None, "cinética compleja sin respaldo"
    if u["event"] < 0.55 and anchor["event"] < 0.60 and u["double"] >= 0.5:
        return None, "cruce en duda"
    if u["p8"] >= 0.80 and anchor["p8"] >= 0.80:
        return None, "duración contradictoria"
    t = prior["t"]
    if max(u["before"], t) < 5.5:
        candidate = t
    elif u["p8"] < 0.5:
        candidate = median((t, u["mode"], timing["before"]))
    else:
        candidate = 0.5 * t + 0.5 * u["median"]
    if not 0 < candidate < 8:
        candidate = t
    return dict(v, t=candidate), "ajuste" if candidate != v["t"] else "previa"


def evaluate(old, m, p, e, f, b, a):
    before, why, _ = previous(old, m, p, e, f, b)
    v = before["anterior"]
    prior = before["final"]
    out = dict(old, anterior=v, previa=prior)
    common = all(
        out[k] and out[k]["side"] == -1 for k in ("base", "principal", "revisada")
    )
    for arm in ARMS:
        key = "final" if arm == "conjunto" else arm
        out[key], decision = decide(v, prior, common, m, p, e, f, b, a, arm)
    return out, decision, why
