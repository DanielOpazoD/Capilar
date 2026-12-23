"""Protecciones fijas para ampliar lecturas y detectar la categoría prolongada."""

import json

import numpy as np

from banco354 import HERE
from medir355 import CAL, DEVELOP
from respaldo357 import long_evidence, stable, strength, supported
from selector356 import PARAM, correct, load

LIMIT = HERE / "Limites357.json"


def config():
    return json.loads(PARAM.read_text()), json.loads(LIMIT.read_text())


def route(m):
    if not supported(m):
        return "registro"
    if m["snr"] <= 4 or m["high"] - m["low"] >= 1 or abs(m["clock"] - m["t"]) > 1:
        return "inestable"
    if m["clock"] >= 8 and m["low"] >= 8 and m["t"] >= 8 and long_evidence(m) > 0.35:
        if m["rank"] >= 0.9 and m["coherence"] >= 0.70:
            return "larga"
        return "sin avance"
    if m["clock"] >= 7.7 or m["high"] >= 8 or m["t"] >= 7.8 or m["high8"] >= -0.60:
        return "frontera"
    if m["clock"] < 5.5:
        return "corta"
    return "lenta" if m["rank"] >= 0.60 and m["coherence"] >= 0.53 else "sin avance"


def proposed(m):
    return 0.5 * (m["t"] + m["clock"])


def qualify(m, kind, params):
    if kind not in params:
        return None
    t = proposed(m)
    if strength(m) <= params[kind]["threshold"]:
        return None
    assert (t >= 8) == (kind == "larga")
    return {"t": t, "side": 1 if t >= 8 else -1, "at": m["start"] + 9.9}


def decide(o, m, settings):
    selector, limits = settings
    mix, pick, choice, gain = correct(o, m, selector)
    kind = route(m)
    narrow = qualify(m, kind, limits["principal"])
    wide = qualify(m, kind, limits["explorar"])
    keep = supported(m) and strength(m) > limits["veto"]
    safe = pick or narrow
    veto = (pick if keep else None) if pick else narrow
    return {
        "base": o,
        "mezcla": mix,
        "selector": pick,
        "principal": safe,
        "filtro": veto,
        "amplia": pick or wide,
    }, {
        "choice": choice,
        "benefit": gain,
        "route": kind,
        "evidence": strength(m),
        "stable": stable(m),
        "direction8": long_evidence(m),
        "extra": narrow is not None and o is None,
    }


def calibrate(rr, explore=False):
    out = {}
    for k, floor in {"corta": 0.85, "lenta": 1.25, "larga": 0.45}.items():
        bad = []
        good = []
        for r in rr:
            m, t = r["m"], r["T"]
            if route(m) != k or (explore and r["base"]):
                continue
            unsafe = (
                not t
                or (t >= 8) != (k == "larga")
                or m["start"] + 9.9 < r["start"] + t - 1e-7
            )
            (bad if unsafe else good).append(strength(m))
        raw = max(bad) if bad else None
        threshold = (
            1e6
            if raw is None
            else max(0.25 if explore else floor, raw + (0.12 if explore else 0.40))
        )
        out[k] = {
            "adverse": len(bad),
            "maxAdverse": raw,
            "threshold": threshold,
            "safe": len(good),
            "above": sum(v > threshold for v in good),
        }
    return out


def main():
    rr = [r for tag in DEVELOP + CAL for r in load(tag)]
    previous = [
        strength(r["m"]) for r in rr if r["base"] and r["T"] and supported(r["m"])
    ]
    data = {
        "principal": calibrate(rr),
        "explorar": calibrate(rr, True),
        "veto": float(np.percentile(previous, 7.5)),
    }
    LIMIT.write_text(json.dumps(data, indent=2) + "\n")
    print(data)


if __name__ == "__main__":
    main()
