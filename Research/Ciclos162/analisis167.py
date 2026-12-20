"""Efectos de cada etapa y criterios de seguridad adicionales al dictamen principal."""

from verificar167 import ROOT, OUT, methods, read, score, stats, suffix
from statistics import mean
from collections import Counter
import json


def load(name):
    return json.loads((ROOT / name).read_text())


def branch(rr):
    p = [r for r in rr if r["T"] is not None]
    prev = [r for r in rr if r["prior160"]]
    a = [r for r in rr if r["event"] and not r["prior160"]]
    b = [r for r in rr if not r["event"] and r["prior160"]]
    both = [
        r
        for r in p
        if score(r, r["event"])["valid"] and score(r, r["prior160"])["valid"]
    ]
    shifts = [
        abs(r["event"]["t90"] - r["T"]) - abs(r["prior160"]["t90"] - r["T"])
        for r in both
    ]

    def changes(group):
        return [
            dict(
                key=r["key"],
                seed=r["seed"],
                slot=r["slot"],
                T=r["T"],
                old=r["prior160"],
                new=r["event"],
                reason=r["reason"],
            )
            for r in group
        ]

    chosen = [r for r in rr if r["diagnostic"].get("beforeAnatomy")]
    rejected = [r for r in chosen if not r["event"]]
    verified = [r for r in p if score(r, r["event"])["valid"]]
    fail = [r for r in rr if score(r, r["event"])["fp"]]
    byclock = {}
    for k in ("frozen", "instant", "delayed", "withoutRestore", "selected"):
        group = [
            dict(r, event={**r["event"], "t90": r["diagnostic"]["clocks"][k]})
            if r["event"]
            else r
            for r in rr
        ]
        byclock[k] = stats(group, "event")
    assert byclock["selected"] == stats(rr, "event")
    return dict(
        both=len(both),
        before=stats(both, "prior160"),
        after=stats(both, "event"),
        better=sum(v < -1e-6 for v in shifts),
        worse=sum(v > 1e-6 for v in shifts),
        gained=sum(
            score(r, r["event"])["hit"] and not score(r, r["prior160"])["hit"]
            for r in both
        ),
        lost=sum(
            not score(r, r["event"])["hit"] and score(r, r["prior160"])["hit"]
            for r in both
        ),
        added=stats(a, "event"),
        discarded=stats(b, "prior160"),
        addedCases=changes(a),
        discardedCases=changes(b),
        filtered=sum(
            bool(r["diagnostic"]) and not r["diagnostic"]["anatomy"]["accepted"]
            for r in rr
        ),
        tracked=sum(bool(r["diagnostic"]) for r in rr),
        priorConfirmations=len(prev),
        unfilteredPositive=sum(r["T"] is not None for r in chosen),
        unfilteredControls=sum(r["T"] is None for r in chosen),
        removedPositive=sum(r["T"] is not None for r in rejected),
        removedControl=sum(r["T"] is None for r in rejected),
        maeOnset=mean(abs(r["event"]["onset"] - r["start"]) for r in verified)
        if verified
        else None,
        maeEnd=mean(
            abs(r["event"]["onset"] - r["start"] + r["event"]["t90"] - r["T"])
            for r in verified
        )
        if verified
        else None,
        false=changes(fail),
        clocks=byclock,
        reasons=Counter(r["reason"] for r in p if not r["event"]),
    )


def main():
    banks = {k: read(f"Lecturas{tag}.json") for k, tag in suffix.items()}
    rows = sum(banks.values(), [])
    cases = load("r162/Lecturasrgb0.json")
    pp = load("r162/Pares.json")
    tests = read("Intervenciones.json")
    seal = read("Dictamen.json")
    report = {k: branch(rr) for k, rr in {**banks, "all": rows, "rgb0": cases}.items()}
    ids = [r["key"] for r in cases if score(r, r["event"])["fp"]]
    controls = {k: v["current"]["fp"] for k, v in tests.items()}
    check = bool(seal["passAll"] and not ids and not any(controls.values()))
    assert pp["all"]["rgb0"]["event"] == stats(cases, "event")
    out = dict(
        banks=report,
        passed=check,
        main=seal["passAll"],
        rgbFalse=ids,
        perturbedFalse=controls,
        noNewVs160=not any(t["prior160"] for t in seal["new"].values())
        and not set(ids).difference(pp["all"]["rgb0"]["prior160"]["fpKeys"])
        and not any(t["newFalse"] for t in tests.values()),
    )
    (OUT / "Etapas.json").write_text(
        json.dumps(out, indent=1, allow_nan=False, ensure_ascii=False) + "\n"
    )
    print("Promoción", check, "Sin falsos nuevos frente al 160", out["noNewVs160"])


if __name__ == "__main__":
    main()
