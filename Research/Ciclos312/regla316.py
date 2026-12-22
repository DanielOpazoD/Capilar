"""Política de una toma. La trayectoria programada no interviene en la regla."""

import json
from functools import lru_cache

import numpy as np

from extraer314 import ROOT
from senal315 import features


def decide(a, obs, old):
    base = a["admitted"].astype(bool)
    t = a["t"].astype(float)
    s = features(obs)
    if len(old) != len(t) or len(obs) != len(t):
        raise ValueError("Lote incoherente")

    def prev(k, default=0.0):
        return np.asarray(
            [float(r[k]) if r.get(k) is not None else default for r in old]
        )

    route = np.asarray([r["via"] for r in old])
    veto = base & (route == "iluminación")
    preserve = base & ~veto
    blank = np.zeros(len(t), bool)
    if not s["ok"].any():
        return {
            "keep": preserve,
            "date": t,
            "scale": np.ones(len(t)),
            "extra": blank,
            "moved": blank,
            "valid": blank,
            "stable": blank,
            "clear": blank,
            "why": np.where(veto, "luz", np.where(preserve, "previa", "sin respaldo")),
        }
    geom = (
        s["ok"]
        & (s["post"] < 5.0)
        & (s["loop"] < 0.60)
        & (s["apart"] < 1.6)
        & (s["common"] >= 34)
        & (s["support"] >= 9)
    )
    stable = geom & (s["spanT"] < 0.45) & (s["jitter"] < 0.28) & (s["shaft"] < 0.18)
    # Cada vista evalúa ambos desenlaces. La puntuación más baja es la que limita el rescate.
    clear = (
        stable
        & (s["minP"] > 0.90)
        & (s["bound"] < 0.08)
        & (s["weak"] > 0.44)
        & (s["confidence"] > 0.55)
        & (s["spanP"] < 0.10)
    )
    reliable = (
        (prev("event") > 0.96)
        & (prev("large", 1) < 0.08)
        & (prev("after", 1) < 0.05)
        & (prev("miss", 1) < 0.35)
        & (prev("floor") > 0.80)
        & (prev("priorP") > 0.90)
    )
    # Una sospecha previa de deriva o riesgo común impide admitir cifras nuevas.
    blocked = np.isin(
        route,
        ["luz en propuesta", "riesgo compartido", "sesgo compartido", "iluminación"],
    )
    delta = s["newT"] - t
    agrees = (abs(delta) < 0.50) & (abs(s["originalT"] - t) < 0.50)
    extra = (
        ~base
        & clear
        & reliable
        & ~blocked
        & agrees
        & (s["shaft"] < 0.16)
        & (s["spanT"] < 0.42)
    )
    # La máscara de extracción ya limita las nuevas propuestas al soporte espacial de 309.
    from regla309 import spatial

    extra &= spatial(a)[1]
    move = (
        preserve
        & stable
        & (s["confidence"] > 0.45)
        & (s["minP"] > 0.7)
        & (t >= 5.5)
        & (t < 8)
    )
    shift = 0.15 * delta.clip(-0.5, 0.5)
    move &= (t + shift < 8) & (t + shift >= 5.5)
    date = np.where(extra, t + 0.35 * delta, np.where(move, t + shift, t))
    extra &= date < 8
    keep = preserve | extra
    why = np.select(
        [veto, move, preserve, extra, clear, stable, geom, s["ok"]],
        [
            "luz",
            "corrección",
            "previa",
            "adicional",
            "riesgo",
            "ambigüedad",
            "trayectorias",
            "geometría",
        ],
        default="sin respaldo",
    )
    # La dispersión entre trayectorias se incorpora a la escala previa a calibración.
    scale = (
        0.3 * (s["upper"] - s["lower"])
        + 0.25 * s["spread"]
        + 0.4 * s["spanT"]
        + 0.12 * abs(delta)
        + 0.08 * s["loop"]
    )
    scale = np.where(s["ok"] & (date >= 5.5), scale.clip(0.40, 1.1), 1.0)
    return {
        "keep": keep,
        "date": date,
        "scale": scale,
        "extra": extra,
        "moved": move,
        "valid": geom,
        "stable": stable,
        "clear": clear,
        "why": why,
    }


@lru_cache(None)
def calibration():
    return json.loads((ROOT / "Desarrollo316.json").read_text())["calibration"]


def intervals(date, scale):
    c = calibration()
    delta = scale * np.where(
        date >= 5.5, c["late"]["multiplier"], c["other"]["multiplier"]
    )
    return np.maximum(date - delta, 0), np.minimum(date + delta, 9.9)


def develop():
    from regla291 import calibrate

    from desarrollo315 import dev, metrics
    from extraer314 import CACHE

    a, e, w, r, h, s, old, t, _scale, why = dev()
    prev = [
        dict(
            via=str(v),
            priorP=w["prob"][i],
            floor=e["floor"][i],
            **{k: r[k][i] for k in ["event", "large", "after", "miss"]},
        )
        for i, v in enumerate(why)
    ]
    res = decide(a, json.loads((CACHE / "sensores.json").read_text()), prev)
    d = np.isin(a["g"], [149, 155, 161])
    y = a["target"]
    assert not np.intersect1d(h[d], h[~d]).size
    usable = (a["g"] == 167) & np.isfinite(y) & res["keep"]
    out = {
        "calibration": {
            key: calibrate(res["date"], y, res["scale"], h, usable & z)
            for key, z in [("late", res["date"] >= 5.5), ("other", res["date"] < 5.5)]
        }
    }
    for g in [149, 155, 161, "total"]:
        subset = d if g == "total" else d & (a["g"] == g)
        base = a["admitted"] & subset
        out[g] = dict(
            previous=metrics(y, a["t"], base),
            candidate310=metrics(y, t, old & subset),
            oldMoved=metrics(y, a["t"], res["moved"] & subset),
            removed=metrics(y, a["t"], base & ~res["keep"]),
            **{
                k: metrics(y, res["date"], res[k] & subset)
                for k in ["moved", "extra", "keep"]
            },
        )
    eligible = s["ok"] & a["admitted"] & d
    out["mixtures"] = {
        str(alpha): metrics(
            y, a["t"] + alpha * (s["newT"] - a["t"]).clip(-0.5, 0.5), eligible
        )
        for alpha in [0, 0.15, 0.25, 0.35]
    }
    out["neural"] = metrics(y, s["newT"], eligible)
    out["nonAdmitted"] = metrics(y, a["t"], s["ok"] & ~a["admitted"] & d)
    print(out["total"], out["calibration"])
    (ROOT / "Desarrollo316.json").write_text(
        json.dumps(out, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    develop()
