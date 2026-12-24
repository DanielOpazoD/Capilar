"""Qué se aprende del mismo instante al ver más muestras. Las etiquetas solo puntúan."""

from collections import defaultdict, Counter
import json
import numpy as np
from evaluar496 import ARCHIVE
from lector496 import verify
from metricas496 import TAGS, auc, band, compare, mark, intervals
from rutas496 import HERE


def knowledge(rows):
    # Primera muestra programada por encima del 90 % antes o al término del segundo 8.
    # Esta pregunta admite igualdad, a diferencia de la categoría clínica experimental.
    valid = [r for r in rows if r["valid"]]
    y = np.array([bool(r["T"] and r["T"] <= 8 + 1e-7) for r in valid])
    aligned = np.array(
        [bool(r["T"] and r["T"] <= 8 + r["origin"] - r["start"] + 1e-7) for r in valid]
    )
    x = np.array([r["dual"]["at8"] for r in valid])
    if not len(x):
        return {}
    assert x.shape == (len(valid), 4)
    curves = {}
    for k, truth in (("programmed", y), ("adjustedOrigin", aligned)):
        curve = []
        for j in range(4):
            score = x[:, j]
            yes = score >= 0.5
            curve.append(
                dict(
                    delay=j * 0.5,
                    **auc(truth, score),
                    hit=int(sum(yes & truth)),
                    falseAlarm=int(sum(yes & ~truth)),
                    positive=int(truth.sum()),
                    meanPositive=float(score[truth].mean()) if truth.any() else None,
                    meanNegative=float(score[~truth].mean())
                    if (~truth).any()
                    else None,
                )
            )
        curves[k] = curve
    return dict(
        n=len(valid),
        hands=len({r["seed"] for r in valid}),
        originChanges=int(sum(y != aligned)),
        **curves,
    )


def grouped(rows):
    # Remuestrear manos completas, manteniendo la serie y el emparejamiento temporal.
    rng = np.random.default_rng(496)
    total = 0
    for tag in TAGS:
        groups = defaultdict(list)
        for r in rows:
            if r["tag"] != tag or not r["valid"]:
                continue
            y = int(bool(r["T"] and r["T"] <= 8 + 1e-7))
            brier = np.square(np.array(r["dual"]["at8"]) - y)
            groups[r["seed"]].append([*(brier[1:] - brier[0]), 1])
        if not groups:
            continue
        a = np.array([np.sum(g, 0) for g in groups.values()])
        total += a[rng.integers(len(a), size=(10000, len(a)))].sum(1)
    total = total[total[:, -1] > 0]
    return np.percentile(total[:, :3] / total[:, 3:], [2.5, 97.5], axis=0).T.tolist()


def matched(rows):
    # Una recuperación y una detención con la misma anatomía. No se comparan al inferir.
    twins = {
        (r["seed"], r["crf"]): r for r in rows if r["case"] == "detenida" and r["valid"]
    }
    active = [
        r for r in rows if r["T"] and r["valid"] and (r["seed"], r["crf"]) in twins
    ]

    def features(r):
        return [
            *r["dual"]["at8"],
            r["dual"]["event"],
            r["risk"]["event"],
            r["clock"]["event"],
        ]

    if not active:
        return {}
    delta = np.array(
        [np.subtract(features(r), features(twins[r["seed"], r["crf"]])) for r in active]
    )
    return {
        label: dict(
            n=len(v),
            ordered=int(sum(v > 1e-6)),
            opposite=int(sum(v < -1e-6)),
            tie=int(sum(abs(v) <= 1e-6)),
            meanDelta=float(v.mean()),
        )
        for label, v in zip(
            ("0", "0.5", "1", "1.5", "dual", "risk", "clock"), delta.T, strict=True
        )
    }


def describe(rows, k):
    c = Counter()
    for r in rows:
        if r["T"] and not r[k]:
            c[r["tissue"]["reason"]] += 1
    return dict(
        track=dict(c),
        newReadings=sum(bool(r[k]) and not r["489T"] for r in rows),
        abstentions=sum(bool(r["T"]) and not r[k] for r in rows),
        correctSeeds=len({r["seed"] for r in rows if mark(r, r[k])["useful"]}),
        controlsByHand=len({r["seed"] for r in rows if not r["T"] and r[k]}),
    )


def audit(rows):
    active = [r for r in rows if r["T"]]
    near = [r for r in active if band(r)]
    keys = {r["seed"] for r in near}
    bandall = [r for r in rows if r["seed"] in keys]
    early = [r for r in rows if r["T"] and r["T"] <= 8]
    return dict(
        at8={
            k: knowledge(v)
            for k, v in [
                ("all", rows),
                ("active", active),
                ("band", near),
                ("bandControls", bandall),
            ]
        },
        matches={
            k: matched(v)
            for k, v in [
                ("all", rows),
                ("band", bandall),
                ("prior", [r for r in rows if r["seed"] in {q["seed"] for q in early}]),
            ]
        },
        blindTime={k: compare(active, k, "centro") for k in ("489T", "496T", "496")},
        causes={k: describe(rows, k) for k in ("489T", "496T", "496")},
    )


def main():
    verify(archive=True)
    rows = list(map(json.loads, ARCHIVE.read_text().splitlines()))
    a = [r for r in rows if r["T"]]
    b = [r for r in a if band(r)]
    assert len(a) == 288 and len(b) == 144
    data = {
        k: audit(v)
        for k, v in [
            ("conjunto", rows),
            *((tag, [r for r in rows if r["tag"] == tag]) for tag in TAGS),
            *((f"crf{c}", [r for r in rows if r["crf"] == c]) for c in (0, 18, 28)),
        ]
    }
    data["intervals"] = {
        k: dict(
            deltaBrier=grouped(g),
            vsCenter={t: intervals(g, t, "centro") for t in ("489T", "496T", "496")},
        )
        for k, g in (
            ("total", a),
            ("banda", b),
            ("fuera", [r for r in a if not band(r)]),
        )
    }
    (HERE / "Retardo496.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    for k in ("all", "active", "band"):
        print(
            k,
            [
                (round(v["brier"], 4), round(v["auc"], 4))
                for v in data["conjunto"]["at8"][k]["programmed"]
            ],
        )
    print("Intervalos de diferencia en Brier", data["intervals"]["banda"]["deltaBrier"])


if __name__ == "__main__":
    main()
