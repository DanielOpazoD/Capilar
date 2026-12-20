"""Descomposición descriptiva posterior al examen, sin volver a entrenar ni cambiar umbrales."""

import json
from verificar167 import OUT, read, score, stats, suffix


def audit(rows):
    cells = {}
    incidents = []
    for r in rows:
        d = r["diagnostic"]
        prev = bool(r["prior160"])
        independent = bool(d and d["eligible"] and d["margin"] > 0)
        passes = bool(d and d["anatomy"]["accepted"] and not d["veto"])
        assert bool(r["event"]) == ((prev or independent) and passes)
        if r["event"]:
            kind = "both" if prev and independent else "only160" if prev else "only166"
            cells.setdefault(kind, []).append(r)
            if score(r, r["event"])["fp"]:
                incidents.append(
                    dict(
                        seed=r["seed"],
                        slot=r["slot"],
                        key=r["key"],
                        source=kind,
                        initialError=r["onset"] - r["start"],
                        estimate=r["event"]["t90"],
                        margin160=d["margin160"],
                        margin166=d["margin"],
                        eligible=d["eligible"],
                        veto=d["veto"],
                        anatomy=d["anatomy"]["accepted"],
                    )
                )
        elif prev:
            cells.setdefault("removed", []).append(r)
    breakdown = {
        k: stats(cells.get(k, []), "prior160" if k == "removed" else "event")
        for k in ("only160", "both", "only166", "removed")
    }
    # Mantener todas las tomas y fechas, aislar decisiones que dependían del 160.
    constrained = [
        dict(
            r,
            event=r["event"]
            if r["diagnostic"].get("eligible") and r["diagnostic"]["margin"] > 0
            else None,
        )
        for r in rows
    ]
    return dict(
        sources=breakdown,
        incidents=incidents,
        withoutInheritedOnly=stats(constrained, "event"),
    )


if __name__ == "__main__":
    banks = {k: read("Lecturas" + v + ".json") for k, v in suffix.items()}
    banks["all"] = sum(banks.values(), [])
    report = {k: audit(rr) for k, rr in banks.items()}
    (OUT / "Herencia.json").write_text(
        json.dumps(report, indent=1, allow_nan=False) + "\n"
    )
    for k, v in report["all"]["sources"].items():
        print(k, v["valid"], v["hit"], v["fp"])
