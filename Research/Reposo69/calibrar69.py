"""Separar selección, calibración de la regla y comprobación ciega de límites."""

from capas66 import save
from evaluar61 import score

from banco_lectura69 import rows
from decision69 import POLICY, decide, describe, manifest, screen


def profiles(name):
    assert name in ("verifica", "ajuste", "limites")
    for r, _, v in rows(name):
        if (item := v["nuevo"]) is None:
            continue
        a = describe(item)
        event = dict(t90=a["t90"], onset=item["start"], at=item["start"] + 9.90)
        yield r, item, dict(**a, **score(r, event), why=screen(item, a))


def calibrate():
    if POLICY.exists():
        raise RuntimeError("Política cerrada, conservar para los exámenes.")
    samples = list(profiles("ajuste"))
    controls = [a["score"] for _, v, a in samples if not a["why"] and a["fp"]]
    limit = max([0.0] + controls)
    rule = dict(
        sources=manifest(),
        active=False,
        enabled=True,
        guard=limit,
        threshold=limit + 0.60,
        fitted=len(samples),
        eligibleControls=len(controls),
    )
    checks = {}
    for name in ("ajuste", "limites"):
        s = [score(r, decide(v, rule)[0]) for r, v, a in profiles(name)]
        checks[name] = {k: sum(a[k] for a in s) for k in ("valid", "hit", "fp")}
    rule["enabled"] = checks["limites"]["fp"] == 0
    rule["checks"] = checks
    save(POLICY, rule)
    print({k: v for k, v in rule.items() if k != "sources"})


if __name__ == "__main__":
    calibrate()
