"""Fijar una barrera sobre los controles de desarrollo y guardar todos los denominadores."""

import math
from collections import Counter

from capas66 import save

from limites72 import calibration, margins
from lotes72 import DEV, table
from politica72 import POLICY, clock, evidence, screen, sources
from senales72 import describe


def development():
    for name in DEV:
        for r, b, p, h in table(name):
            a = describe(p["reference"], p["signal"], p["trial"], h) if h else None
            yield dict(
                name=name,
                r=r,
                a=a,
                base=b,
                why=screen(a) if a else "inicial",
                upper=margins(h)[0] if h else None,
            )


def select(films, cal):
    report = {}
    worst = []
    for name in DEV:
        rows = [v for v in films if v["name"] == name]
        weak = [v for v in rows if not v["why"]]
        neg = [evidence(v["a"]) for v in weak if v["r"]["T"] is None]
        if neg:
            worst.append(max(neg))
        report[name] = dict(
            total=len(rows),
            controls=sum(v["r"]["T"] is None for v in rows),
            passed=len(weak),
            strict=sum(v["a"] is not None and v["upper"] + cal["extra"] < 0.1 for v in rows),
            passedControls=len(neg),
            maxControl=max(neg, default=None),
            reasons=dict(Counter(v["why"] for v in rows if v["why"])),
        )
    limit = math.ceil((max([1.80, *worst]) + 0.20) * 100) / 100
    for name in DEV:
        proposed = [v for v in films if v["name"] == name and not v["why"] and evidence(v["a"]) >= limit]
        assert all(v["r"]["T"] is not None for v in proposed)
        new = [v for v in proposed if not v["base"]]
        error = [abs(clock(v["a"]) - v["r"]["T"]) for v in new]
        report[name].update(
            proposals=len(proposed),
            afterAbstention=len(new),
            hits=sum(e < 0.5 for e in error),
            mae=sum(error) / len(error) if error else None,
        )
    return dict(threshold=limit, calibration=cal, development=report)


if __name__ == "__main__":
    if POLICY.exists():
        raise FileExistsError(POLICY)
    sets = list(development())
    cfg = select(sets, calibration())
    print(cfg["threshold"], sum(r["afterAbstention"] for r in cfg["development"].values()))
    save(POLICY, dict(**cfg, sources=sources()))
