"""Conservar la distribución completa, incluidas las manos sin cifras."""

from metricas281 import ROOT, read, report, matched, compare, KEYS
from comparar281 import groups
from contraste281 import pairs
import json


def summarize(rows, listing):
    slow = [r for r in rows if 6 <= (r["T"] or 0) < 8]
    paired = list(pairs(rows, listing))
    positive = {a["key"]: v for a, b, v in paired}
    blocks = {
        f"{i / 2:.1f}": [r for r in slow if i <= 2 * r["T"] < i + 1]
        for i in range(12, 16)
    }
    assert sum(map(len, blocks.values())) == len(slow)
    for name, key in [("guante", "True"), ("sin guante", "False")]:
        blocks[name] = [
            r for r in slow if positive.get(r["key"], {}).get("gloved") == key
        ]
    blocks["sin pareja directa"] = [r for r in slow if r["key"] not in positive]
    assert sum(
        len(blocks[k]) for k in ["guante", "sin guante", "sin pareja directa"]
    ) == len(slow)
    for name in sorted({v["intervention"] for _, _, v in paired}):
        blocks["cambio " + name] = [
            r for r in slow if positive.get(r["key"], {}).get("intervention") == name
        ]
    details = {k: {m: report(v, m) for m in KEYS} for k, v in blocks.items()}
    same = [v for v in slow if v["244"] and v["280"]]
    # El número de manos que ganan y pierden aciertos distingue un clúster de varias mejoras.
    diffs = []
    for hand in sorted({v["seed"] for v in slow}):
        count = lambda k: sum(compare(v, k)[0] < 0.5 for v in slow if v["seed"] == hand)
        diffs.append(count("280") - count("244"))
    return dict(
        strata=details,
        uniqueHands=len(diffs),
        handsBetter=sum(d > 0 for d in diffs),
        handsWorse=sum(d < 0 for d in diffs),
        sameSize=len(same),
        maxDateChange=max(abs(v["244"]["t90"] - v["280"]["t90"]) for v in same),
        paired256=matched(slow, "256", "280"),
    )


if __name__ == "__main__":
    a, b, *_ = groups()
    doc = dict(
        exam=summarize(a, "Gemelos281.csv"),
        confirm=summarize(b, "GemelosConfirmacion.csv"),
    )
    path = ROOT / "Estratos.json"
    if not path.exists():
        path.write_text(
            json.dumps(doc, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
        )
    assert read(path) == doc
    print(
        "Estratos completos. Cambios por mano",
        [(r["handsBetter"], r["handsWorse"]) for r in doc.values()],
    )
