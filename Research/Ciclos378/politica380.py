"""Decisiones retrospectivas sobre un único perfil, sin conocer el simulador."""

from politica369 import eligible
from politica375 import evaluate as previous


def supported(m, p, e, f, model):
    return (
        eligible(m, p)
        and m["rank"] >= 0.65
        and m["coherence"] >= 0.60
        and m["optical"] >= -1
        and e["upper"] <= 0.1
        and e["strong"] >= 1
        and min(f["central"]["ev"], f["multi"]["ev"]) > 0
        and model["event"] >= 0.80
        and (m["coherence"] >= 0.80 or model["event"] >= 0.95)
        and model["p8"] < 0.25
        and 0 < model["median"] < 8
    )


def refine(t, m, model):
    median = model["median"]
    if t < 5.5 and median < 6 and 0 < m["t"] < 6:
        return (median + m["t"]) / 2
    if model["p8"] < 0.2 and 5 <= median < 8:
        return (median + t) / 2
    if model["p8"] > 0.5 and median > t:
        # No reclasificar un caso solo por la distribución condicional.
        v = 0.65 * t + 0.35 * median
        if v < 8:
            return v
    return t


def decide(v, m, p, e, f, a, arm="conjunto"):
    if not m["valid"]:
        return v, "sin seguimiento"
    model = a[arm]
    if not v:
        if not supported(m, p, e, f, model):
            return None, "sin confirmación"
        t = model["median"]
        return {"side": -1, "t": t, "at": m["start"] + 9.9}, "nueva cifra"
    if v["side"] != -1:
        return v, "previa"
    if model["event"] < 0.4 and max(f["central"]["ev"], f["multi"]["ev"]) < 0:
        return None, "cruce contradictorio"
    if model["p8"] >= 0.85:
        return None, "duración contradictoria"
    t = refine(v["t"], m, model)
    return dict(v, t=t), "ajuste" if t != v["t"] else "previa"


def evaluate(old, m, p, e, f, a):
    prior, why = previous(old, m, p, e, f)
    v = prior["final"]
    out = dict(old, anterior=v)
    for arm in ("normal", "local", "errores", "ambos", "conjunto"):
        key = "final" if arm == "conjunto" else arm
        out[key], reason = decide(v, m, p, e, f, a, arm)
    return out, reason, why
