"""Diagnóstico retrospectivo de la correspondencia física. Solo datos históricos 472."""

from collections import Counter
import json
import numpy as np
from lote474 import HERE, OLD, WORK, rows


def summary(rr):
    def quantiles(k):
        x = [r[k] for r in rr if r[k] is not None]
        if not x:
            return None
        return dict(n=len(x), p10median90=np.percentile(x, [10, 50, 90]).tolist())

    return dict(
        n=len(rr),
        geometric=sum(r["geo"] for r in rr),
        signal=sum(r["signal"] for r in rr),
        joint=sum(r["geo"] and r["signal"] for r in rr),
        reasons=dict(Counter(r["reason"] for r in rr)),
        summary={
            k: quantiles(k)
            for k in [
                "score",
                "support",
                "distance",
                "blanch",
                "anchorError",
                "tipError",
            ]
        },
    )


def main():
    data = []
    seen = {}
    for tag in ("examen", "replica", "extra", "confirmacion"):
        loc = json.loads((WORK / f"contacto472{tag}.json").read_text())
        src = rows(472, tag)
        assert set(loc) == {r["key"] for r in src}
        for r in src:
            a = loc[r["key"]]
            assert seen.setdefault(r["sha"], a) == a
            case = r["case"]
            err = None
            tip = None
            if tag in ("examen", "replica"):
                with np.load(OLD / f"verdad/{r['seed']}.npz") as ref:
                    assert ref["sha"].item() == src[src.index(r) // 9 * 9]["sha"]
                    target = ref["atlas"][0]
                    if r["center"]["anchor"] is not None:
                        err = float(np.linalg.norm(r["center"]["anchor"] - target))
                    if a["tip"] is not None:
                        tip = float(np.linalg.norm(a["tip"] - target))
            geo = (a["score"] or 0) >= 0.4 and a["distance"] <= 20
            signal = (a["blanch"] or 0) > 4
            data.append(
                dict(
                    a,
                    case=case,
                    seed=r["seed"],
                    crf=r["crf"],
                    glove=r["glove"],
                    neighbor=r["neighbor"],
                    anchorError=err,
                    tipError=tip,
                    geo=geo,
                    signal=signal,
                )
            )
    assert len(data) == 792 and len({r["seed"] for r in data}) == 88
    report = {"total": summary(data)}
    for k in ("case", "glove", "neighbor", "crf"):
        for v in sorted({r[k] for r in data}):
            report[f"{k}_{v}"] = summary([r for r in data if r[k] == v])
    truth = [r for r in data if r["anchorError"] is not None]
    report["within20"] = summary([r for r in truth if r["anchorError"] <= 20])
    report["outside20"] = summary([r for r in truth if r["anchorError"] > 20])
    report["rgbPositive"] = summary(
        [r for r in truth if r["crf"] == 0 and r["case"] == "llega"]
    )
    report["incident"] = [
        r
        for r in data
        if r["seed"] == 31028052 and r["case"] == "nula" and r["crf"] == 0
    ][0]
    (HERE / "Contacto474.json").write_text(
        json.dumps(report, allow_nan=False, indent=2) + "\n"
    )
    for k, v in report.items():
        if k != "incident":
            print(
                k,
                v["n"],
                v["geometric"],
                v["signal"],
                v["joint"],
                v["reasons"],
                [
                    (a, round(b["p10median90"][1], 2))
                    for a, b in v["summary"].items()
                    if b
                ],
            )


if __name__ == "__main__":
    main()
