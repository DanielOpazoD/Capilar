"""Política selectiva sobre el registro anterior. No recibe la etiqueta, el par ni el tiempo real."""

import json
from functools import lru_cache

import numpy as np

from senal321 import ROOT

REPORT = ROOT / "Desarrollo322.json"
COHORTS = (149, 155, 161)
FIELDS = ("date", "sd", "floor", "guard", "response", "risk", "variation")


def vector(t, s):
    return [
        s["date"] - t,
        s["t0"] - t,
        s["t3"] - t,
        s["response"],
        s["sd"],
        s["guard"],
        s["risk"],
        s["variation"],
        s["upper"] - s["lower"],
    ]


def fit(rows, features, y, mask):
    # Los predictores solo usan diferencias entre relojes y medidas de desacuerdo.
    ix = [
        i
        for i in np.flatnonzero(mask & np.isfinite(y))
        if rows[i]["244"] and rows[i]["316"] and features[i]
    ]
    t = np.asarray([rows[i]["244"]["t90"] for i in ix])
    x = np.asarray([vector(u, features[i]) for u, i in zip(t, ix, strict=True)])
    mean = x.mean(0)
    sd = x.std(0).clip(0.02)
    dx = ((x - mean) / sd).clip(-3, 3)
    target = (y[ix] - t).clip(-0.5, 0.5)
    weights = np.linalg.solve(dx.T @ dx + len(t) * np.eye(x.shape[1]), dx.T @ target)
    return {"n": len(t), "mu": mean.tolist(), "sd": sd.tolist(), "w": weights.tolist()}


def adjust(t, s, model):
    x = (np.asarray(vector(t, s)) - model["mu"]) / model["sd"]
    return float(np.clip(x.clip(-3, 3) @ model["w"], -0.15, 0.15))


def anatomy(s):
    if s["status"] != "ok":
        return False
    r = s["radius"]
    return (
        r > 0
        and s["advantage"] < 1.5
        and s["displacement"] < 0.42 * r
        and s["expectedOld"] < 0.30 * r
    )


def stable(s):
    return (
        s["floor"] > 0.80
        and s["risk"] < 0.095
        and s["variation"] < 0.15
        and s["sd"] < 0.35
        and 0.25 < s["response"] < 1.6
    )


def propose(old, s, model, mode="ridge"):
    # Las versiones congeladas son los únicos generadores de candidatos.
    if old["244"]:
        if not old["316"]:
            return None, "luz", 0.0
        t = old["244"]["t90"]
        if not s:
            return t, "previa", 1.0
        delta = 0.0
        if stable(s):
            if mode == "ridge":
                delta = adjust(t, s, model)
            elif mode == "mix":
                delta = 0.15 * np.clip(s["date"] - t, -0.5, 0.5)
            elif mode == "blend":
                delta = 0.5 * adjust(t, s, model) + 0.075 * np.clip(
                    s["date"] - t, -0.5, 0.5
                )
            elif mode != "baseline":
                raise ValueError(mode)
        if t + delta >= 8 or t + delta < 5.5:
            delta = 0.0
        return float(t + delta), "ajuste" if delta else "previa", scale(s, t)
    event = old["316"] or old["310"]
    if not event:
        return None, "sin propuesta", 0.0
    t = event["t90"]
    if not anatomy(s):
        return None, "centro", 0.0
    if not stable(s) or s["prob"] < 0.95 or s["guard"] < 0.42:
        return None, "ambigüedad", 0.0
    if abs(s["date"] - t) > 0.4 or s["sd"] > 0.25:
        return None, "desacuerdo", 0.0
    if s["upper"] >= 8 or t >= 7.7:
        return None, "frontera", 0.0
    return float(t + 0.2 * (s["date"] - t)), "adicional", scale(s, t)


def scale(s, t):
    return float(
        np.clip(
            0.32 * (s["upper"] - s["lower"])
            + 0.40 * s["sd"]
            + 0.20 * abs(s["date"] - t)
            + 0.08 * abs(s["response"] - 1),
            0.36,
            1.2,
        )
    )


@lru_cache(None)
def parameters():
    return json.loads(REPORT.read_text())


def decide(old, s):
    config = parameters()
    t, reason, width = propose(old, s, config["model"], config["mode"])
    if t is None:
        return None, reason
    event = old["244"] or old["316"] or old["310"]
    level = "late" if t >= 5.5 else "other"
    d = config["calibration"][level]["multiplier"] * width
    if not np.isfinite(t + d) or not 0 < t <= 9.9 or d <= 0:
        raise ValueError("Fecha inválida")
    return {
        "t90": t,
        "at": event["at"],
        "onset": event["onset"],
        "lo": max(0.0, t - d),
        "hi": min(9.9, t + d),
    }, reason


def develop():
    from explorar303 import metrics
    from regla291 import calibrate

    from desarrollo320 import data

    rows, features, g, y, hands = data()
    use = np.isin(g, COHORTS)
    assert not np.intersect1d(hands[use], hands[~use]).size
    model = fit(rows, features, y, use)
    cross = {k: fit(rows, features, y, use & (g != k)) for k in COHORTS}
    out = {"model": model, "studies": {}}
    date = np.asarray([(r["244"] or {}).get("t90", 0.0) for r in rows])
    for name in ["244", "316"]:
        t = np.asarray([(r[name] or {}).get("t90", 0.0) for r in rows])
        out[name] = metrics(y, t, use & (t > 0))
    for mode in ["baseline", "ridge", "mix", "blend"]:
        choices = [
            propose(row, s, cross.get(k, model), mode)
            for row, s, k in zip(rows, features, g, strict=True)
        ]
        t = np.asarray([u[0] or 0.0 for u in choices])
        valid = (t > 0) & use
        base = (date > 0) & valid
        new = (date == 0) & valid
        out["studies"][mode] = {
            "total": metrics(y, t, valid),
            "common": metrics(y, t, base),
            "added": metrics(y, t, new),
            "changed": int((base & (t != date)).sum()),
            "cohorts": {str(k): metrics(y, t, valid & (g == k)) for k in COHORTS},
        }
        print(mode, out["studies"][mode]["total"], out["studies"][mode]["added"])
    # Se toma el menor error medio entre variantes sin pérdida de aciertos frente a la mezcla sin corrección.
    base = out["studies"]["baseline"]["total"]
    eligible = [
        k
        for k, v in out["studies"].items()
        if v["total"]["hit"] >= base["hit"] and v["total"]["large"] <= base["large"]
    ]
    mode = min(eligible, key=lambda k: out["studies"][k]["total"]["mae"])
    out["mode"] = mode
    result = [
        propose(row, s, model, mode) for row, s in zip(rows, features, strict=True)
    ]
    t = np.asarray([u[0] or 0.0 for u in result])
    widths = np.asarray([u[2] or 1.0 for u in result])
    val = (g == 167) & (t > 0) & np.isfinite(y)
    out["calibration"] = {
        name: calibrate(t, y, widths, hands, val & condition)
        for name, condition in [("late", t >= 5.5), ("other", t < 5.5)]
    }
    print(mode, out["244"], out["calibration"])
    REPORT.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    develop()
