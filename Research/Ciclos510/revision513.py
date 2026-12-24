"""Revisar una cifra de 496 si el mismo tejido contradice su lado de ocho segundos.

La revisión nunca abre abstenciones. Si se acepta, el lector debe esperar a
9,9 s desde la retirada estimada y emitir únicamente el aviso ≥8 s.
"""

from math import isfinite

INPUTS = ("valid", "tracked", "496", "local", "dual", "risk")
# Límite obtenido en los bancos de desarrollo descritos en Revision513.md.
SPREAD = 0.15


def _number(x):
    return type(x) in (float, int) and -1e100 < x < 1e100 and isfinite(x)


def _review(r, spread=SPREAD):
    evidence = {}

    def result(reason, upgrade=False):
        return dict(upgrade=upgrade, reason=reason, evidence=evidence)

    if not isinstance(r, dict) or r.get("valid") != 1 or r.get("tracked") != 1:
        return result("falta seguimiento del tejido")
    p = r.get("496")
    if not isinstance(p, dict) or p.get("side") != -1:
        return result("sin cifra previa")
    t = p.get("t")
    if not _number(t) or not 7.5 <= t < 8:
        return result("cifra fuera de la franja de revisión")
    z, n, d = (r.get(k) for k in ("local", "dual", "risk"))
    if not all(isinstance(v, dict) for v in (z, n, d)):
        return result("faltan observaciones")
    # observed8 es el déficit normalizado en 8 s. crossing exige dos
    # observaciones sucesivas del lado recuperado (luz488.estimate).
    deficit, forecast, crossing, end = (
        z.get(k) for k in ("observed8", "forecast", "crossing", "end")
    )
    if not all(_number(x) for x in (deficit, forecast, crossing, end)):
        return result("sin cruce local sostenido")
    evidence.update(deficit8=deficit, crossing=crossing, forecast=forecast, end=end)
    if not (deficit >= 0.10 and 8 <= forecast <= 9.9 and 8 <= crossing <= 9):
        return result("cruce tardío sin corroboración local")
    if z.get("advanced") is not True or end > 0.10:
        return result("sin recuperación final concordante")
    event, risk, point = n.get("event"), d.get("event"), n.get("point")
    if not (
        all(_number(x) for x in (event, risk, point))
        and 0.8 <= min(event, risk) <= max(event, risk) <= 1
        and 7.5 <= point <= 9.9
    ):
        return result("la red no respalda la recuperación en la franja tardía")
    # pointSD corresponde al reloj general y beforeSD al condicionado a <8 s.
    # La dispersión entre redes no equivale al error temporal de una película.
    clocks = n.get("pointSD"), n.get("beforeSD")
    if not all(_number(v) and v >= 0 for v in clocks):
        return result("sin dispersión válida")
    evidence.update(dispersion=max(clocks))
    if evidence["dispersion"] > spread:
        return result("relojes temporales dispersos")
    return result("cifra corta contradicha por cruce local sostenido", True)


def predict(r):
    """Dictamen auxiliar sobre una sola toma, sin acceder a la referencia."""
    return _review(r)
