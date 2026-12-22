"""Solo desarrollo. Comparar correcciones de fecha y admisiones sobre otras manos."""

import json
from itertools import product

import numpy as np
from regla291 import calibrate

from archivo333 import dev
from regla334 import CONFIG, classification, estimates, gate, internal, learned, scale


def metrics(y, h, keep, t, side):
    real = np.isfinite(y)
    fp = keep & ~real
    valid = keep & real
    e = np.abs(y - t)
    ok = valid & (e < 0.5)
    opposite = valid & (side != 0) & ((side > 0) != (y >= 8))
    right = valid & ~opposite & (side != 0)
    return {
        "valid": int(valid.sum()),
        "fp": int(fp.sum()),
        "badHands": len(set(h[fp])),
        "hit": int(ok.sum()),
        "joint": int((ok & right).sum()),
        "correct": int(right.sum()),
        "wrong": int(opposite.sum()),
        "mae": float(e[valid].mean()) if valid.any() else None,
        "large": int((valid & (e >= 1)).sum()),
        "hands": len(set(h[valid])),
    }


def choose(z, y, h, g, v):
    base = z["admitted"].astype(bool)
    fit = g == "fit"
    check = g == "select"
    selected = check & base & (z["t"] >= 6.20) & np.isfinite(y)
    risk = []
    for a in [0, 0.35, 0.65, 1.0]:
        t = z["t"] + a * v["shift"]
        r = metrics(y, h, selected, t, np.where(t >= 8, 1, -1))
        r["amplitude"] = a
        r["bigNew"] = int((selected & (abs(t - y) >= 1) & (abs(z["t"] - y) < 1)).sum())
        risk.append(r)
    best = min(
        (r for r in risk if not r["bigNew"] and r["hit"] >= risk[0]["hit"]),
        key=lambda r: (r["mae"], -r["joint"]),
    )
    amplitude = best["amplitude"]
    new = v["new"]
    candidates = []
    for level in product(
        [0.995, 0.99, 0.985, 0.98, 0.975, 0.96],
        [0.78, 0.68, 0.58, 0.48],
        [0.25, 0.45, 0.70],
        [0.75, 1.0, 1.35],
    ):
        add = gate(z, v, level)[0] & ~base
        # No se elige una configuración que introduzca alarmas o errores grandes en ninguna de las dos series.
        unsafe = add & (fit | check) & (~np.isfinite(y) | (abs(new - y) >= 1))
        if unsafe.any():
            continue
        r = metrics(y, h, add & check, new, np.where(new >= 8, 1, -1))
        if (
            r["valid"] < 3
            or r["hands"] < 3
            or r["hit"] < 0.84 * r["valid"]
            or r["mae"] > 0.30
        ):
            continue
        candidates.append((r["joint"], r["hit"], -r["mae"], level, r))
    pick = (
        max(candidates, key=lambda p: p[:3])
        if candidates
        else (0, 0, 0, (0.995, 0.78, 0.25, 0.75), None)
    )
    method = {"expand": bool(candidates), "amplitude": amplitude, "level": pick[3]}
    keep, t, _ = internal(z, v, method)
    selected = check & keep & (t >= 6.20)
    sides = []
    for p in [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80]:
        side = classification(t, v, p)
        r = metrics(y, h, selected, t, side)
        r["limit"] = p
        sides.append(r)
    # Una clasificación errónea pesa el doble que una decisión correcta en esta comparación.
    method["limit"] = max(
        sides, key=lambda r: (r["joint"] - 2 * r["wrong"], r["correct"], -r["wrong"])
    )["limit"]
    return {
        **method,
        "clockStudy": risk,
        "eligibleLevels": len(candidates),
        "additions": pick[4],
        "sideStudy": sides,
    }


def main():
    z, y, h, g = dev()
    model = learned(z, y, g == "fit")
    v = estimates(z, model)
    config = choose(z, y, h, g, v)
    config["model"] = model
    keep, t, _ = internal(z, v, config)
    side = classification(t, v, config["limit"])
    print(
        "Regla",
        config["level"],
        config["limit"],
        config["amplitude"],
        config["expand"],
        config["eligibleLevels"],
        config["additions"],
    )
    for name in ("fit", "select"):
        m = g == name
        old = z["admitted"].astype(bool) & m
        print(
            name,
            metrics(y, h, old, z["t"], np.where(z["t"] >= 8, 1, -1)),
            metrics(y, h, keep & m, t, side),
        )
        print("Extras", metrics(y, h, keep & m & ~old, t, side))
    use = (g == "cal") & keep & np.isfinite(y)
    for k, band, unit in [
        ("early", t < 6.20, np.ones(len(t))),
        ("late", t >= 6.20, scale(z)),
    ]:
        r = calibrate(t, y, unit, h, use & band)
        config[k] = r["multiplier"]
        config[k + "Calibration"] = r
        print(k, r)
    config["roles"] = {
        k: {"hands": len(set(h[g == k])), "profiles": int((g == k).sum())}
        for k in ("fit", "select", "cal")
    }
    CONFIG.write_text(json.dumps(config, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
