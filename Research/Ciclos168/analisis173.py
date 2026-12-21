"""Auditar los pasos de admisión, el veto temporal y los costes de las abstenciones."""

from verificar173 import OUT, read, suffix, stats, score
from pares168 import load
from statistics import mean
import json


def valid(r, k):
    return score(r, r[k])["valid"]


def decisions(rr):
    monitored = [r for r in rr if r["idx"] is not None]
    initial = [r for r in monitored if r["diagnostic"]["beforeAnatomy"]]
    eligible = [r for r in initial if r["diagnostic"]["anatomy"]["accepted"]]
    rejected = [r for r in eligible if r["diagnostic"]["clocks"]["falseEnd"]]
    assert len(eligible) - len(rejected) == sum(bool(r["event"]) for r in rr)

    def counterfactual(group):
        trial = [
            dict(
                r,
                event=dict(
                    t90=r["diagnostic"]["clocks"]["selected"],
                    at=r["onset"] + 9.9,
                    onset=r["onset"],
                ),
            )
            for r in group
        ]
        return stats(trial, "event")

    def condition(key):
        return dict(
            takes=len(key),
            recovery=sum(r["T"] is not None for r in key),
            controls=sum(r["T"] is None for r in key),
        )

    shared = [r for r in rr if valid(r, "event") and valid(r, "prior166")]
    delta = [
        abs(r["event"]["t90"] - r["T"]) - abs(r["prior166"]["t90"] - r["T"])
        for r in shared
    ]
    points = [r for r in rr if valid(r, "event")]

    def clock(k):
        times = [r["diagnostic"]["clocks"][k] for r in points]
        e = [abs(v - r["T"]) for r, v in zip(points, times)]
        return dict(
            n=len(e),
            mae=mean(e) if e else None,
            hit=sum(v < 0.5 for v in e),
            large=sum(v >= 1 for v in e),
        )

    def performance(k):
        rows = [r for r in rr if valid(r, k)]
        err = [r[k]["t90"] - r["T"] for r in rows]
        return dict(
            n=len(rows),
            premature=sum(e <= -0.5 for e in err),
            late=sum(e >= 0.5 for e in err),
            onset=mean(abs(r[k]["onset"] - r["start"]) for r in rows) if rows else None,
            final=mean(
                abs(r[k]["onset"] + r[k]["t90"] - r["T"] - r["start"]) for r in rows
            )
            if rows
            else None,
        )

    return dict(
        inputs=condition(rr),
        tracked=condition(monitored),
        beforeAnatomy=condition(initial),
        beforeTiming=counterfactual(eligible),
        veto=counterfactual(rejected),
        removedKeys=[r["key"] for r in rejected],
        after=stats(rr, "event"),
        shared=dict(
            n=len(shared),
            before=stats(shared, "prior166"),
            after=stats(shared, "event"),
            improved=sum(e < -1e-6 for e in delta),
            worse=sum(e > 1e-6 for e in delta),
        ),
        components={k: performance(k) for k in ("prior154", "prior166", "event")},
        alternatives={
            k: clock(k) for k in ("previous", "base", "posterior", "selected")
        },
        recovered=stats([r for r in rr if not r["prior166"]], "event"),
        lost=stats([r for r in rr if not r["event"]], "prior166"),
        origin={
            label: stats(
                [r for r in rr if bool(r["prior154"]) == a and bool(r["last"]) == b],
                "event",
            )
            for label, a, b in [
                ("both", True, True),
                ("only154", True, False),
                ("only136", False, True),
                ("neither", False, False),
            ]
        },
    )


def evaluate():
    groups = {k: read(f"Lecturas{v}.json") for k, v in suffix.items()}
    for k, v in suffix.items():
        ini = read(f"Inicio{v}.json")
        assert ini == [
            dict(key=r["key"], confirmed=bool(r["diagnostic"].get("beforeAnatomy")))
            for r in groups[k]
        ]
    rr = sum(groups.values(), [])
    groups["all"] = rr
    groups["sixEight"] = [r for r in rr if 6 <= (r["T"] or -1) < 8]
    stages = {k: decisions(rows) for k, rows in groups.items()}
    decision = read("Dictamen.json")
    inputs = load("Pares.json")["all"]
    stress = read("Intervenciones.json")
    labels = {k: v["current"]["fp"] for k, v in stress.items()}
    assert (
        labels["original"] == stages["estres"]["after"]["fpKeys"]
        or sorted(labels["original"]) == stages["estres"]["after"]["fpKeys"]
    )
    assert stress["original"]["current"]["valid"] == stages["estres"]["after"]["valid"]
    paired = {k: v["fpKeys"] for k, v in inputs.items()}
    # Incluimos también la calibración intercambiada como control de sensibilidad.
    result = dict(
        main=decision["passAll"],
        noNew=decision["noNewFP"],
        pairs=paired,
        perturbations=labels,
        promote=decision["passAll"]
        and not any(paired.values())
        and not any(labels.values()),
        noNewVs166=not any(d["prior166"] for d in decision["new"].values())
        and not any(v["newFalse"] for v in stress.values())
        and all(
            not set(paired[k]) - set(load("Pares.json")["prior166"][b]["fpKeys"])
            for k, b in [("rgbRGB", "rgb"), ("movMov", "mov")]
        ),
        stages=stages,
    )
    (OUT / "Etapas.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )
    print(
        "Promoción", result["promote"], "Sin nuevos frente al 166", result["noNewVs166"]
    )


if __name__ == "__main__":
    evaluate()
