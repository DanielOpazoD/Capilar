"""Diagnóstico exploratorio posterior. No se instala como política del lector."""

from verificar173 import read, stats, score, suffix, OUT
import json


def run():
    data = sum((read("Lecturas" + tag + ".json") for tag in suffix.values()), [])
    groups = {}
    for k in ("last", "prior154", "prior166"):
        shared = [
            r for r in data if score(r, r[k])["valid"] and score(r, r["event"])["valid"]
        ]
        extended = [r for r in data if not r[k] and r["event"]]
        absent = [r for r in data if not r["event"] and r[k]]
        groups[k] = dict(
            sharedBefore=stats(shared, k),
            sharedAfter=stats(shared, "event"),
            additional=stats(extended, "event"),
            discarded=stats(absent, k),
            extraRows=[
                dict(
                    seed=r["seed"],
                    slot=r["slot"],
                    target=r["T"],
                    proposed=r["event"]["t90"],
                    clocks=r["diagnostic"]["clocks"],
                )
                for r in extended
            ],
        )
    active = [r for r in data if r["diagnostic"].get("clocks")]

    # Inspección de dos de las cuatro condiciones necesarias del veto.
    def inspect(rows):
        z = [r["diagnostic"]["clocks"] for r in rows]
        return dict(
            n=len(rows),
            excess=sum(v["excess"] > 1.5 for v in z),
            state=sum(v["revised"] < -1.4 for v in z),
            both=sum(v["excess"] > 1.5 and v["revised"] < -1.4 for v in z),
            vetoed=sum(v["falseEnd"] for v in z),
        )

    early = [
        r
        for r in active
        if r["T"] and r["diagnostic"]["clocks"]["selected"] <= r["T"] - 0.5
    ]
    # Peso del cambio medio de error por las admisiones nuevas. Se mantiene fijo
    # el universo de fechas compartidas al comparar los dos relojes.
    base = groups["prior166"]
    old = stats(data, "prior166")
    new = stats(data, "event")
    transition = dict(
        removed=base["sharedBefore"]["mae"] - old["mae"],
        clock=base["sharedAfter"]["mae"] - base["sharedBefore"]["mae"],
        additional=new["mae"] - base["sharedAfter"]["mae"],
    )
    assert abs(sum(transition.values()) - new["mae"] + old["mae"]) < 1.0e-8
    out = dict(
        groups=groups,
        checkAll=inspect(active),
        checkEarly=inspect(early),
        transition=transition,
    )
    print(out["checkAll"], out["checkEarly"], transition)
    (OUT / "Diagnostico.json").write_text(
        json.dumps(out, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
