"""Hipótesis secundaria tras examen. Misma cobertura, instante y lado que 478R."""

from statistics import median
from politica490 import timing


def revised(r):
    p = r["478R"]
    if not p or p["side"] == 1:
        return p, "sin cifra"
    q = r["486"]
    c, b = r["clock"], r["boundary"]
    t = p["t"]
    # Un cruce temprano independiente de dos relojes locales puede refutar
    # una predicción tardía compartida por modelos entrenados con los mismos bancos.
    x, y = r["local"].get("forecast"), r["stability"].get("forecast")
    if (
        x
        and y
        and abs(x - y) <= 0.5
        and max(x, y) + 0.6 < t
        and c["late"] < 0.05
        and c["event"] > 0.90
        and max(x, y) < 6.5
    ):
        return dict(p, t=max(t - 0.6, (x + y) / 2)), "dos curvas tempranas"
    if t < 6.5:
        return p, "cifra corta"
    a, both = r["local"].get("time"), r["stability"].get("time")
    margin = r["local"].get("uncertainty")
    if (a and both and abs(a - both) <= 0.4) or margin is None or margin > 0.02:
        return timing(r), "protección óptica"
    # Admitir un desplazamiento mayor solo cuando dos estimaciones acotadas
    # por el lado ya aceptado coinciden. La confianza del cruce por sí sola
    # no decide la duración de un episodio que ya se aceptó.
    v = c["before"]
    w = min(b["point"], 7.99)
    if (
        abs(w - v) <= 0.45
        and c["beforeSD"] <= 0.35
        and min(c["event"], b["event"]) >= 0.70
        and c["late"] < 0.60
    ):
        target = median((v, w, q["t"]))
        weight = 0.85 if abs(target - t) > 0.30 else 0.65
        return dict(
            p, t=t + max(-0.60, min(0.60, weight * (target - t)))
        ), "consenso condicional"
    return q, "corrección fija"
