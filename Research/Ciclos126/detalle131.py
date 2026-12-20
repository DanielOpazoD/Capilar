"""Cuantificar el coste de esperar y cómo cambia el error en casos comunes."""

from verificar131 import read, score, OUT, suffix
import json
from statistics import median
from collections import Counter


def audit(rr, method):
    dates = [r for r in rr if r[method]]
    ok = [r for r in dates if score(r, r[method])["valid"]]

    def stats(values):
        if not values:
            return None
        a = sorted(values)
        return dict(
            n=len(a), min=a[0], median=median(a), max=a[-1], mean=sum(a) / len(a)
        )

    return dict(
        announced=len(dates),
        falseControls=sum(r["T"] is None for r in dates),
        falseEarly=sum(score(r, r[method])["early"] for r in dates),
        laterThanTen=sum(score(r, r[method])["over10"] for r in dates),
        announcement=stats([r[method]["at"] - r["start"] for r in dates]),
        waitFromT90=stats([r[method]["at"] - r["start"] - r["T"] for r in ok]),
        withdrawalError=stats([r[method]["onset"] - r["start"] for r in ok]),
        signedT90Error=stats([r[method]["t90"] - r["T"] for r in ok]),
        absoluteError=stats([abs(r[method]["t90"] - r["T"]) for r in ok]),
        absoluteAtLeast1=sum(abs(r[method]["t90"] - r["T"]) >= 1 for r in ok),
    )


def summarize(rr):
    same = [r for r in rr if all(score(r, r[m])["valid"] for m in ("base", "event"))]
    delta = [
        abs(r["event"]["t90"] - r["T"]) - abs(r["base"]["t90"] - r["T"]) for r in same
    ]
    important = []
    for r in rr:
        a, b = [score(r, r[k]) for k in ["base", "event"]]
        if a["emitted"] != b["emitted"] or a["hit"] != b["hit"] or a["fp"] or b["fp"]:
            important.append(
                dict(
                    hand=r["seed"],
                    slot=r["slot"],
                    T=r["T"],
                    before=a,
                    after=b,
                    why=r["reason"],
                    key=r["key"],
                )
            )
    return dict(
        reasons=Counter(r["reason"] for r in rr),
        methods={k: audit(rr, k) for k in ["base", "prev", "event"]},
        same=dict(
            n=len(same),
            better=sum(x < -1e-6 for x in delta),
            worse=sum(x > 1e-6 for x in delta),
            before=audit(same, "base"),
            after=audit(same, "event"),
        ),
        changes=important,
    )


if __name__ == "__main__":
    results = {
        k: summarize(read("Lecturas" + tag + ".json")) for k, tag in suffix.items()
    }
    (OUT / "Detalle.json").write_text(
        json.dumps(results, ensure_ascii=False, allow_nan=False, indent=1) + "\n"
    )
