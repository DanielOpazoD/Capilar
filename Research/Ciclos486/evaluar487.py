"""Auditoría de desarrollo exclusivamente sobre las cinco series históricas de 484."""

from collections import Counter
import json
from pathlib import Path

import cv2
import numpy as np

from estabilidad487 import predict
from metricas448 import mark
from recentrar481 import direct, realign
from revision484 import revised
from superficie468 import estimate

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / "build/ciclos480"
SERIES = {
    "confirmacion": ("extra", "repeticion"),
    "inicial": ("examen", "replica"),
    "desarrollo": ("desarrollo",),
}


def data(tags):
    for tag in tags:
        maps = json.loads((CACHE / f"superficie484{tag}.json").read_text())
        for r in json.loads((CACHE / f"features{tag}.json").read_text()):
            key = r["key"]
            if r["recenter"]["used"]:
                with np.load(
                    CACHE / "local480" / (key + ".npz"), allow_pickle=False
                ) as z:
                    assert z["sha"].item() == r["sha"]
                    samples = {k: z[k] for k in z.files if k not in ("summary", "sha")}
                corrected, diagnostic = realign(samples, r["trajectory"])
                assert diagnostic["used"]
                surface = estimate(corrected)
            else:
                surface = maps[key]["surface"]
            s = predict(surface)
            baseline, _ = revised(r)
            t = s["time"]
            aux = None
            if r["valid"] and t is not None:
                aux = dict(
                    t=t if t < 8 else None,
                    side=-1 if t < 8 else 1,
                    at=r["origin"] + 9.9,
                )
            yield dict(
                r,
                s=s,
                baseline=baseline,
                aux=aux,
                veto=None if s["veto"] else baseline,
                contact=aux if direct(r["trajectory"]) else None,
            )


def metrics(rows, key):
    counts = Counter()
    for r in rows:
        counts.update(mark(r, r[key]))
    return {
        k: counts[k]
        for k in [
            "positive",
            "control",
            "emitted",
            "fp",
            "early",
            "wrong",
            "point",
            "hit",
            "correctLong",
            "useful",
        ]
    } | dict(mae=counts["error"] / counts["point"] if counts["point"] else None)


def diagnostic(r):
    s = r["s"]
    return dict(
        seed=r["seed"],
        crf=r["crf"],
        case=r["case"],
        limit=r["limit"],
        contact=direct(r["trajectory"]),
        estimate=r["baseline"],
        **{
            k: s[k]
            for k in (
                "forecast",
                "time",
                "crossing",
                "sustained",
                "retained",
                "flips",
                "shift",
                "crossShift",
                "crossFlips",
                "end",
                "rebound",
                "overshoot",
                "event",
                "veto",
                "reversals",
                "reason",
            )
        },
    )


def report(rows):
    band = [r for r in rows if r["T"] and 7.5 <= r["T"] <= 8.5]
    available = [r["s"] for r in band if r["s"]["forecast"] is not None]
    matched = [s for s in available if s["crossing"] is not None and s["observed"] == 4]

    def scores(group):
        return {
            key: metrics(group, key) for key in ("baseline", "aux", "contact", "veto")
        }

    return dict(
        files=len(rows),
        hands=len({r["seed"] for r in rows}),
        all=scores(rows),
        band=scores(band),
        supportInBand=len(available),
        flipsInBand=sum(s["flips"] > 0 for s in available),
        allCrossingsInBand=len(matched),
        crossFlipsInBand=sum(s["crossFlips"] > 0 for s in matched),
        baselineFalse=[diagnostic(r) for r in rows if mark(r, r["baseline"])["fp"]],
        auxFalse=[diagnostic(r) for r in rows if mark(r, r["aux"])["fp"]],
        baselineWrong=[diagnostic(r) for r in rows if mark(r, r["baseline"])["wrong"]],
        vetoedUseful=[
            diagnostic(r)
            for r in rows
            if r["s"]["veto"] and mark(r, r["baseline"])["useful"]
        ],
    )


def main():
    if not __debug__:
        raise ValueError("Activar aserciones")
    cv2.setNumThreads(1)
    result = {}
    for title, tags in SERIES.items():
        rows = list(data(tags))
        assert len(rows) == (144 if title == "desarrollo" else 576)
        assert len({r["key"] for r in rows}) == len(rows)
        result[title] = report(rows)
        print(title, result[title]["all"], flush=True)
    (HERE / "Resultados487.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
