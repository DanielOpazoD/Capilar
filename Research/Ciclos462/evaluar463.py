"""Auditar el color residual sobre todas las manos históricas de 460, sin usar 466."""

from pathlib import Path
import json
import numpy as np
from mapas462 import WORK, bank

HERE = Path(__file__).resolve().parent


def rows(tags):
    b = bank("460")
    for tag in tags:
        pred = json.loads((WORK / f"centro460{tag}.json").read_text())
        assert len(pred) == len(b.GROUPS[tag]) * 9
        for seed in b.GROUPS[tag]:
            for r in b.validate(seed):
                obs = pred[r["key"]]["rest"]
                label = None
                if r["recovery"] is not None:
                    d = 1 - np.array(r["recovery"])
                    assert d[15] > 0
                    label = float(np.median(d[[255, 270, 285]]) / d[15])
                yield dict(**r, x=obs, expected=label)


def metrics(data):
    checked = [r for r in data if r["x"]["end"] is not None]
    known = [r for r in checked if r["expected"] is not None]
    empty = [r for r in checked if r["case"] == "nula"]
    result = dict(
        total=len(data),
        hands=len({r["seed"] for r in data}),
        usable=len(checked),
        emptyUsed=len(empty),
        known=len(known),
    )
    if not known:
        return result
    a = np.array([r["x"]["rawEnd"] for r in known])
    b = np.array([r["x"]["end"] for r in known])
    t = np.array([r["expected"] for r in known])
    delta = np.abs(a - t) - np.abs(b - t)
    by = {seed: [] for seed in {r["seed"] for r in known}}
    for r, d in zip(known, delta, strict=True):
        by[r["seed"]].append(float(d))
    gain = np.array([np.mean(errors) for errors in by.values()])
    # Un solo valor por mano para el intervalo, aun con varios formatos utilizables.
    rng = np.random.default_rng(463)
    ci = np.quantile(
        gain[rng.integers(len(gain), size=(5000, len(gain)))].mean(1), [0.025, 0.975]
    )
    return dict(
        result,
        handMeanImprovement=float(gain.mean()),
        handBootstrap95=ci.tolist(),
        rawMAE=float(abs(a - t).mean()),
        correctedMAE=float(abs(b - t).mean()),
        medianRaw=float(np.median(abs(a - t))),
        medianCorrected=float(np.median(abs(b - t))),
        rawBias=float((a - t).mean()),
        correctedBias=float((b - t).mean()),
        betterHands=int((gain > 0).sum()),
        comparedHands=len(gain),
        better=int((delta > 0).sum()),
        insideRange=sum(
            r["x"]["endLow"] <= r["expected"] <= r["x"]["endHigh"] for r in known
        ),
    )


def screen(data):
    # Estas reglas descriptivas no son el lector. Cuantificar falsas apariencias de cruce.
    def summary(rr):
        return {
            k: sum(r["case"] == k for r in rr) for k in ("llega", "detenida", "nula")
        }

    strong = [
        r for r in data if (r["x"]["score"] or 0) >= 0.6 and r["x"]["strength"] > 7
    ]
    out = {"total": summary(data), "strong": summary(strong)}
    for k in ("rawEnd", "end", "endHigh"):
        for cut in (0.07, 0.10):
            out[k + str(cut)] = summary([r for r in strong if r["x"][k] < cut])
    out["time"] = summary([r for r in strong if r["x"]["time"] is not None])
    return out


def matched(data):
    """Orden de dos intensidades finales dentro de una misma mano y codificación."""
    rr = {}
    for r in data:
        key = (r["seed"], r["crf"])
        if r["case"] != "nula" and r["x"]["end"] is not None:
            rr.setdefault(key, {})[r["case"]] = r["x"]
    pairs = [
        (item["llega"], item["detenida"]) for item in rr.values() if len(item) == 2
    ]
    result = {"possible": len(data) // 3, "pairs": len(pairs)}
    if pairs:
        for k in ("rawEnd", "end", "endHigh"):
            d = np.array([s[k] - p[k] for p, s in pairs])
            result[k] = dict(
                ordered=int((d > 0).sum()),
                ties=int((d == 0).sum()),
                medianSeparation=float(np.median(d)),
            )
    return result


def main():
    data = list(rows(["desarrollo", "examen", "replica", "extra"]))
    assert len(data) == 648 and len({r["seed"] for r in data}) == 72
    groups = {"total": data}
    for k in ("crf", "light", "motion", "neighbor", "case"):
        for val in sorted({r[k] for r in data}):
            groups[f"{k}_{val}"] = [r for r in data if r[k] == val]
    groups["strong"] = [
        r for r in data if (r["x"]["score"] or 0) >= 0.6 and r["x"]["strength"] > 7
    ]
    results = {name: metrics(group) for name, group in groups.items()}
    results["appearance"] = screen(data)
    results["matched"] = {
        k: matched(groups[k]) for k in ("total", "crf_0", "crf_18", "crf_28")
    }
    (HERE / "Resultados463.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    print(results["total"])
    print(results["appearance"])


if __name__ == "__main__":
    main()
