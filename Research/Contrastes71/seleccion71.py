"""Cierre exclusivamente con manos de desarrollo. Una vez escrito no sobrescribir la política."""

import json
import math
import sys
from collections import Counter

import numpy as np
from capas66 import save
from evaluar61 import score, stats

from banco71 import HERE, ROOT
from bandas71 import calibrate, summarize
from espectro71 import coherent, signal
from historico71 import eligible
from lotes71 import table
from politica71 import POLICY, decide, evidence, measures, screen, sources

DEV = ("ajuste", "prev-calibra", "prev-69-ajuste")
SAFETY = ("seguridad", "prev-seguro", "prev-69-limites")


def get(name):
    assert name in DEV + SAFETY
    for r, prior, p, y in table(name, with_truth=name == "ajuste"):
        v, s, q = p["reference"], p["signal"], p["trial"]
        a = None
        reason = "sin evidencia inicial"
        if eligible(v, s):
            assert q
            a = measures(v, s, q)
            reason = screen(v, s, q, a)
        yield dict(
            r=r,
            base=prior,
            v=v,
            s=s,
            q=q,
            y=y,
            a=a,
            why=reason,
            score=evidence(a) if a else None,
            name=name,
        )


def select(rows):
    before = {}
    limits = []
    for name in DEV + SAFETY:
        part = [v for v in rows if v["name"] == name]
        allowed = [v for v in part if not v["why"]]
        neg = [v["score"] for v in allowed if v["r"]["T"] is None]
        if neg:
            limits.append(max(neg))
        before[name] = dict(
            films=len(part),
            passFilter=len(allowed),
            controls=len(neg),
            maxControl=max(neg, default=None),
            rejected=dict(Counter(v["why"] for v in part if v["why"])),
        )
    # Una sola barrera para todas las cámaras. Nunca usar el máximo de un examen.
    stress = json.loads((ROOT / "adversos.json").read_text())
    assert stress and all(r["name"] in DEV + SAFETY for r in stress)

    def compatible(r):
        if not r["admitted"]:
            return False
        x = np.load(ROOT / "estres" / (r["mode"] + "-" + r["key"] + ".npy"), allow_pickle=False)
        return coherent(signal(x))

    left = [r["score"] for r in stress if compatible(r)]
    worst = max(left, default=0.0)
    limits.append(worst)
    threshold = max(2.30, math.ceil((max(limits) + 0.30) * 20) / 20.0)
    samples = [(v["r"]["seed"], v["y"], summarize(v["q"])) for v in rows if v["y"]]
    adj = calibrate(samples)
    rule = dict(
        threshold=threshold,
        calibration=adj,
        stress=dict(
            total=len(stress),
            hardControls=len({v["key"] for v in stress}),
            admitted=sum(v["admitted"] for v in stress),
            maxBeforeColor=max(r["score"] for r in stress if r["admitted"]),
            compatible=len(left),
            maxControl=worst,
        ),
    )
    for name, record in before.items():
        pairs = []
        for v in rows:
            if v["name"] != name:
                continue
            evt, _ = decide(v["v"], v["s"], v["q"], rule)
            pairs.append((v["r"], score(v["r"], evt)))
        record["trial"] = stats(pairs)
        assert record["trial"]["fp"] == 0
    return dict(**rule, development=before)


def preview(rows):
    order = [
        "z",
        "old",
        "t90",
        "spread",
        "sd",
        "d",
        "sup",
        "m",
        "gsup",
        "margin",
        "sep",
        "null",
        "raw",
        "change",
        "risk",
    ]
    results = []
    for v in rows:
        if v["a"] is None:
            continue
        results.append(
            dict(
                name=v["name"],
                key=v["r"]["key"],
                seed=v["r"]["seed"],
                target=v["r"]["T"],
                case=v["r"].get("mode", v["r"]["case"]),
                prior=bool(v["base"]),
                why=v["why"],
                score=v["score"],
                **v["a"],
            )
        )
    results.sort(key=lambda x: -x["score"])
    save(ROOT / "desarrollo.json", results)
    print("name T mode previous reason score", *order)
    for v in results[:20] + [v for v in results if v["target"] is None][:8]:
        print(
            v["name"],
            round(v["target"] or 0, 2),
            v["case"],
            v["prior"],
            v["why"],
            round(v["score"], 2),
            *[round(v[k], 3) for k in order],
        )


if __name__ == "__main__":
    assert not POLICY.exists()
    names = DEV + SAFETY if "--cerrar" in sys.argv or "--seguridad" in sys.argv else DEV
    rows = [v for name in names for v in get(name)]
    preview(rows)
    if names == DEV + SAFETY:
        rule = select(rows)
        print("Umbral", rule["threshold"])
        for name, r in rule["development"].items():
            print(name, r["passFilter"], r["controls"], r["maxControl"], r["trial"])
        if "--cerrar" in sys.argv:
            save(POLICY, dict(**rule, sources=sources()))
            save(
                HERE / "Desarrollo.json",
                dict(used=list(names), threshold=rule["threshold"], details=rule["development"]),
            )
