"""Decisión de una sola toma. Las propuestas adicionales deben sobrevivir ambas reconstrucciones."""

import json
from functools import lru_cache
import numpy as np
from plano296 import signature
from regla250 import allowed, measures
from regla291 import calibrate
from senales308 import ROOT, CACHE


def spatial(a):
    subset = allowed(a, measures(a)) & (a["late"] > 0.8) & (a["t"] >= 5.85)
    result = np.zeros(len(subset), bool)
    if subset.any():
        u = signature(a["profile"][subset])
        result[subset] = (u["count"] >= 4) & (u["fall"] > 0.06) & (u["strength"] > 0.10)
    return subset, result & (a["rg"][:, 0] < 0.24)


def choose(a, e, w, r):
    old = a["admitted"].astype(bool)
    t = a["t"].astype(float)
    candidate, support = spatial(a)
    # El percentil de los máximos en las últimas cuatro ventanas combina vistas y redes.
    event = (
        support
        & (e["bound"] < 0.095)
        & (e["floor"] > 0.75)
        & (e["p3"] > 0.90)
        & (r["event"] > 0.94)
        & (w["prob"] > 0.85)
    )
    robust = event & (e["fragility"] < 0.06) & (e["wobble"] < 0.16) & (e["sd"] < 0.28)
    agree = (
        robust
        & (abs(e["clock"] - t) < 0.40)
        & (a["width"] < 0.45)
        & (r["large"] < 0.08)
    )
    below = agree & (e["upper"] < 8) & (r["after"] < 0.08)
    threat = w["drift"] | (
        (w["shaft"] > 0.014) & (w["z"] > 1.7) & (w["halo"] > 0.025) & (w["turn"] >= 1)
    )
    light = (
        threat
        & (t >= 3)
        & (
            (w["prob"] < 0.94)
            | (w["tail"] > 0.06)
            | (abs(t - w["date"]) > 0.60)
            | (e["floor"] < 0.80)
            | (abs(e["clock"] - t) > 0.50)
        )
    )
    shared = (
        (t >= 5.5)
        & (t < 8)
        & (r["miss"] > 0.35)
        & (e["sd"] > 0.20)
        & (r["joint"] > 0.15)
    )
    extra = below & ~threat & ~shared
    keep = (old & ~light & ~shared) | extra
    date = np.where(extra, t + 0.25 * (e["clock"] - t), t)
    scale = (
        0.30 * (e["upper"] - e["lower"])
        + 0.25 * e["sd"]
        + 0.50 * e["wobble"]
        + 0.60 * r["absolute"]
        + 0.15 * r["joint"]
        + 0.12 * abs(e["clock"] - date)
    ).clip(0.30, 1.4)
    scale = np.where(date >= 5.5, scale, 1.0)
    route = np.select(
        [
            old & light,
            old & shared,
            old,
            extra,
            below & threat,
            below,
            agree,
            robust,
            event,
            support,
            candidate,
        ],
        [
            "iluminación",
            "sesgo compartido",
            "previa",
            "adicional",
            "luz en propuesta",
            "riesgo compartido",
            "frontera",
            "desacuerdo",
            "inestable",
            "existencia",
            "soporte",
        ],
        default="otros controles",
    )
    stages = dict(
        previous=old,
        candidate=candidate,
        support=support,
        event=event,
        robust=robust,
        agree=agree,
        below=below,
        added=extra,
        removed=old & ~keep,
        final=keep,
    )
    return keep, date, scale, route, stages


@lru_cache(None)
def calibration():
    return json.loads((ROOT / "Desarrollo309.json").read_text())["calibration"]


def intervals(date, scale):
    c = calibration()
    delta = scale * np.where(
        date >= 5.5, c["late"]["multiplier"], c["other"]["multiplier"]
    )
    return (date - delta).clip(0, 9.9), (date + delta).clip(0, 9.9)


def develop():
    from explorar303 import data, metrics
    from archivo311 import selected

    a, w, r, hands = data()
    with np.load(CACHE / "dev.npz", allow_pickle=False) as f:
        e = dict(f)
    assert np.array_equal(e.pop("calculated"), selected(a))
    y = a["target"]
    dev = np.isin(a["g"], [149, 155, 161])
    keep, t, scale, route, stages = choose(a, e, w, r)
    previous = a["admitted"]
    assert np.array_equal(t[previous], a["t"][previous])
    assert not np.intersect1d(hands[dev], hands[~dev]).size
    valid = (a["g"] == 167) & keep & np.isfinite(y)
    cal = {
        name: calibrate(t, y, scale, hands, valid & mask)
        for name, mask in [("late", t >= 5.5), ("other", t < 5.5)]
    }
    out = {"calibration": cal}
    for group in [149, 155, 161, "all"]:
        use = dev if group == "all" else a["g"] == group
        out[group] = {
            k: metrics(y, t if k in ("added", "final") else a["t"], m & use)
            for k, m in stages.items()
        }
        out[group]["handsAdded"] = len(np.unique(hands[use & stages["added"]]))
    # Comparar las mezclas globales con 244 sobre fechas ya aceptadas.
    subset = dev & previous & (a["t"] >= 5.5) & (a["t"] < 8)
    out["dates"] = {"244": metrics(y, t, subset)}
    for alpha in (0.15, 0.30, 0.50):
        for k in ["t0", "t1", "t2", "t3", "clock"]:
            shifts = alpha * (e[k] - t).clip(-0.45, 0.45)
            out["dates"][k + "_" + str(alpha)] = metrics(y, t + shifts, subset)
    print(out["all"], cal)
    (ROOT / "Desarrollo309.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    develop()
