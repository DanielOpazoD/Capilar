"""Selección en desarrollo y comprobación de margen con manos separadas. Nunca lee los exámenes."""

import sys

import numpy as np
from evaluar61 import score
from relevo67 import read

from banco68 import ROOT, save
from decisiones68 import POLICY, manifest, proposal
from evidencia68 import extract

DEV = ("desarrollo67", "ajuste")
GUARD = "limites"
METHODS = ("robust", "dual", "optical", "state", "late", "context", "contextRGB", "consensus")
PROFILES = {
    "amplio": dict(
        spread=1.25, diff=2.2, end=0.145, local=0.16, minimum=0.40, previous=0.32, agree=0.46
    ),
    "cauto": dict(
        spread=0.90, diff=1.55, end=0.106, local=0.115, minimum=0.59, previous=0.52, agree=0.61
    ),
    "estrecho": dict(
        spread=0.70, diff=1.2, end=0.075, local=0.092, minimum=0.64, previous=0.65, agree=0.69
    ),
}
for i, (p, c, diff, spread) in enumerate(
    ((0.93, 0.85, 1.0, 0.65), (0.9, 0.90, 0.9, 0.55), (0.8, 0.80, 1.25, 0.75), (0.9, 0.85, 1.0, 0.60))
):
    PROFILES[f"testigo{i + 1}"] = dict(PROFILES["cauto"], previous=p, conf=c, diff=diff, spread=spread)


def rows(name):
    assert name in (*DEV, GUARD)
    source = read(ROOT / f"{name}.json")
    old = read(ROOT / f"{name}-previo.json")
    trials = extract(name)
    bank = []
    for r, b, p in zip(source, old, trials, strict=True):
        assert p["key"] == b["key"] == r["key"]
        bank.append((r, b["event"], p["votes"]))
    return bank


def candidates(bank, rule):
    a = []
    for r, old, votes in bank:
        if old:
            continue
        e = proposal(votes, rule)
        if not e:
            continue
        y = score(r, e)
        a.append(
            dict(
                key=r["key"],
                T=r["T"],
                type=r["case"],
                condition=r["condition"],
                score=e["score"],
                slow=r["case"] == "lento",
                **y,
            )
        )
    return a


def summary(added):
    errors = [a["error"] for a in added if a["valid"]]
    return dict(
        n=len(added),
        fp=sum(a["fp"] for a in added),
        slow=sum(a["slow"] and a["valid"] for a in added),
        hit=sum(a["hit"] for a in added),
        hitslow=sum(a["slow"] and a["hit"] for a in added),
        severe=sum(e >= 1.0 for e in errors),
        mae=float(np.mean(errors)) if errors else None,
    )


def run(names):
    banks = {k: rows(k) for k in names}
    results = []
    floor = {}
    for profile, settings in PROFILES.items():
        for mix in ("sensor", "curva", "unido"):
            for method in METHODS:
                rule = dict(**settings, profile=profile, mix=mix, method=method)
                groups = {k: candidates(v, rule) for k, v in banks.items()}
                dev = sum((v for k, v in groups.items() if k in DEV), [])
                worst = max([2.5] + [a["score"] for a in dev if a["fp"]])
                # Dos controles. Proteger el margen del candidato de desarrollo y verificar sin reajustar.
                # Un testigo adicional no debe bajar el corte de la familia de origen.
                floor.setdefault((method, mix), worst)
                above = max(worst, floor[method, mix]) + 0.80
                visits = {k: summary([a for a in v if a["score"] > above]) for k, v in groups.items()}
                added = [a for a in dev if a["score"] > above]
                rule.update(above=above)
                total = summary(added)
                hits = total["hit"]
                penalty = total["n"] - hits
                merit = hits + total["hitslow"] * 2.0 - penalty * 2.0 - total["severe"] * 5.0
                results.append(
                    dict(rule=rule, raw=summary(dev), byGroup=visits, dev=total, merit=merit)
                )
    return results


def choose(results):
    # El límite adicional puede vetar el candidato elegido, nunca escoger otro con los mismos datos.
    best = max(results, key=lambda v: (v["merit"], v["dev"]["hit"], -(v["dev"]["mae"] or 100.0)))
    active = best["merit"] > 0 and best["dev"]["hitslow"] > 0 and not best["byGroup"][GUARD]["fp"]
    return dict(rule=best["rule"], active=active, choice=best, search=results, sources=manifest())


if __name__ == "__main__":
    names = sys.argv[1:]
    if names == ["fijar"]:
        results = run((*DEV, GUARD))
        final = choose(results)
        print(final["active"], final["choice"])
        if POLICY.exists():
            assert read(POLICY) == final
        else:
            save(POLICY, final)
    else:
        assert names and set(names) <= set((*DEV, GUARD))
        results = run(names)
        save(ROOT / "Pruebas.json", results)
        for r in sorted(results, key=lambda v: -v["merit"])[:8]:
            print(
                r["rule"]["method"],
                r["rule"]["profile"],
                r["rule"]["mix"],
                round(r["rule"]["above"], 2),
                r["dev"],
            )
