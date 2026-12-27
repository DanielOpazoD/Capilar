"""Política predefinida en desarrollo y calibración de intervalos por mano."""

import json
from functools import lru_cache

import numpy as np
from explorar303 import data, metrics, study
from regla250 import allowed, measures
from regla291 import calibrate
from riesgo303 import GROUPS
from senales301 import ROOT


def choose(a, e, r):
    old = a["admitted"].astype(bool)
    t = a["t"].astype(float)
    # La reconstrucción y la estimación de existencia ya están calculadas.
    pool = (
        ~old & ~a["veto"] & a["available"] & (a["late"] > 0.80) & (t >= 5.7) & (t < 7.9)
    )
    possible = (
        pool
        & allowed(a, measures(a), soft=1.0)
        & (a["stop"] < 0.16)
        & (abs(a["post"][:, 1] - t) < 0.4)
    )
    event = possible & (r["event"] > 0.94) & (e["floor"] > 0.95) & (e["tail"] < 0.085)
    credible = event & (a["width"] < 0.45) & (e["sd"] < 0.30) & (e["width"] < 0.85)
    safe = credible & (r["large"] < 0.08) & (r["joint"] < 0.25) & (r["miss"] < 0.45)
    extra = safe & (e["hi"] < 8.0) & (r["after"] < 0.08)
    # Un reloj preciso condicionado a un cruce puede dar una fecha en una detención.
    # Solo se considera una fecha después de la comprobación de existencia.
    threat = e["drift"] | (
        (e["shaft"] > 0.014) & (e["z"] > 1.7) & (e["halo"] > 0.025) & (e["turn"] >= 1)
    )
    corroborated = (
        (e["prob"] > 0.94) & (e["tail"] < 0.060) & (abs(t - e["date"]) < 0.60)
    )
    light = threat & ~corroborated
    common = (t >= 5.5) & (t < 8) & (r["joint"] > 0.25) & (r["miss"] > 0.35)
    keep = (old | extra) & ~light & ~common
    added = keep & ~old
    date = np.where(added, t + (0.30 * (e["cross"] - t)).clip(-0.12, 0.12), t)
    why = np.select(
        [
            light & (old | extra),
            old & common,
            old & threat,
            old,
            added,
            safe,
            credible,
            event,
            possible,
            pool,
        ],
        [
            "iluminación",
            "sesgo compartido",
            "corroborada",
            "previa",
            "adicional",
            "frontera",
            "riesgo",
            "intervalo ancho",
            "existencia",
            "soporte",
        ],
        default="otros controles",
    )
    stages = {
        "previous": old,
        "pool": pool,
        "possible": possible,
        "event": event,
        "precision": credible,
        "safety": safe,
        "beforeLight": extra,
        "added": added,
        "removed": old & ~keep,
        "common": old & common,
        "light": old & light,
        "final": keep,
    }
    # La incertidumbre debe poder aumentar aunque coincidan los relojes.
    scale = (
        0.50 * e["width"]
        + 0.20 * e["sd"]
        + 0.60 * r["absolute"]
        + 0.15 * r["joint"]
        + 0.08 * abs(e["correlation"])
        + 0.12 * abs(e["date"] - date)
    ).clip(0.30, 1.40)
    scale = np.where(date >= 5.5, scale, 1.0)
    return keep, date, scale, why, stages


@lru_cache(None)
def calibration():
    return json.loads((ROOT / "Desarrollo304.json").read_text())["calibration"]


def intervals(dates, scale, cal):
    radius = scale * np.where(
        dates >= 5.5, cal["late"]["multiplier"], cal["other"]["multiplier"]
    )
    return np.maximum(dates - radius, 0), np.minimum(dates + radius, 9.9)


def develop():
    a, e, r, hands = data()
    y = a["target"]
    dev = np.isin(a["g"], GROUPS)
    keep, date, scale, _, stages = choose(a, e, r)
    assert np.array_equal(date[keep & a["admitted"]], a["t"][keep & a["admitted"]])
    valid = keep & np.isfinite(y) & (a["g"] == 167)
    cal = {
        key: calibrate(date, y, scale, hands, valid & group)
        for key, group in [("late", date >= 5.5), ("other", date < 5.5)]
    }
    res = {
        "calibration": cal,
        "stages": {
            k: metrics(y, date if k in ("final", "added") else a["t"], dev & mask)
            for k, mask in stages.items()
        },
    }
    res["campaigns"] = {
        str(g): {
            k: metrics(y, date, mask & (a["g"] == g))
            for k, mask in stages.items()
            if k in ("previous", "final", "added", "removed")
        }
        for g in GROUPS
    }
    (ROOT / "Desarrollo304.json").write_text(
        json.dumps(res, indent=2, allow_nan=False) + "\n"
    )
    (ROOT / "Variantes303.json").write_text(
        json.dumps(study(a, e, r), indent=2, allow_nan=False) + "\n"
    )
    print(res["stages"]["previous"], res["stages"]["final"], cal)


if __name__ == "__main__":
    develop()
