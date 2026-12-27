"""Decisión individual. El metadato del simulador solo se usa al puntuar."""

from instante510 import predict as instant
from revision513 import predict as revisit
from confirmar511 import review

OMIT = dict(
    sinRevision="revision",
    sinAmpliar="expand",
    sinParcial="partial",
    sinFreno="kinetic",
    sinSecuencia="network",
    sinConfirmar="holdout",
)


def classify(r, *, revision=True, expand=True, **kwargs):
    p = r["496"]
    if p:
        if revision and r["review"]["upgrade"]:
            return dict(side=1, t=None, at=r["origin"] + 9.9), "cifra corta revisada"
        return p, "se conserva 496"
    if not expand:
        return None, "sin ampliar"
    m = review(r, **kwargs)
    if m["side"] is None:
        return None, m["reason"]
    return dict(side=m["side"], t=m["t"], at=r["origin"] + 9.9), m["reason"]


def decide(r, diagnostics=False):
    r["first"] = instant(r)
    r["review"] = revisit(r)
    r["514"], r["reason514"] = classify(r)
    if diagnostics:
        for k, flag in OMIT.items():
            r[k] = classify(r, **{flag: False})[0]
    return r
