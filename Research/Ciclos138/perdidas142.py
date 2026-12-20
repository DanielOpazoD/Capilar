"""Localizar las pérdidas frente a los lectores de comparación. Diagnóstico posterior."""

import json
from collections import Counter
from verificar143 import OUT, read, suffix, score


def compare(rows, old):
    lost = [r for r in rows if r[old] and not r["event"]]
    persistent = [r for r in lost if r["diagnostic"].get("persistent")]
    return dict(
        lost=len(lost),
        reasons=dict(Counter(r["reason"] for r in lost)),
        priorHits=sum(score(r, r[old])["hit"] for r in lost),
        marginOnly=len(persistent),
        priorHitsBeyondMargin=sum(score(r, r[old])["hit"] for r in persistent),
        priorFalseBeyondMargin=sum(score(r, r[old])["fp"] for r in persistent),
        hands=len(set(r["seed"] for r in persistent)),
    )


def main():
    output = {}
    for k, tag in suffix.items():
        rr = read("Lecturas" + tag + ".json")
        groups = dict(
            all=rr,
            slow=[r for r in rr if 6 <= (r["T"] or 0) < 8],
            controls=[r for r in rr if r["T"] is None],
        )
        output[k] = {
            g: {old: compare(rows, old) for old in ("base", "prev", "last")}
            for g, rows in groups.items()
        }
    (OUT / "Perdidas.json").write_text(
        json.dumps(output, indent=1, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
