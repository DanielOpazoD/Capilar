"""Exploración posterior al protocolo. ¿Qué aporta 399 donde 392 pierde apoyo?"""

import json
from pathlib import Path

import numpy as np

from estudio399 import ci, methods, pairs


def diagnose(rows, z):
    from referencia392 import extract

    old = extract(z)
    values, _ = methods(z)
    values["external392"] = 25 * old[:, :, :13]
    seeds = np.array([r["seed"] for r in rows])
    a, b = pairs(rows, "light")
    ok = z["valid"][a] & z["valid"][b] & (abs(z["start"][a] - z["start"][b]) < 1e-5)
    a, b = a[ok], b[ok]
    supported = old[:, :, 13] > 0
    count = supported[a].astype(int) + supported[b].astype(int)
    out = {}
    for level in (0, 1, 2):
        ix, t = np.where(count == level)
        k = seeds[a[ix]]
        d = {"windows": len(ix), "hands": len(set(k))}
        if len(ix):
            errors = {
                m: abs(x[a[ix], t] - x[b[ix], t]).mean(1)
                for m, x in values.items()
                if level == 2 or m != "external392"
            }
            d["mae"] = {m: float(x.mean()) for m, x in errors.items()}
            d["differences"] = {
                m: ci(errors["local"] - x, k) for m, x in errors.items() if m != "local"
            }
        out[str(level)] = d
    return out


if __name__ == "__main__":
    import banco384
    import banco390

    report = {}
    for label, bank in (("384", banco384), ("390", banco390)):
        tags = ("examen", "replica")
        profiles = [bank.profiles(tag) for tag in tags]
        z = {k: np.concatenate([p[k] for p in profiles]) for k in profiles[0]}
        report[label] = diagnose(bank.read(*tags), z)
    Path(__file__).with_name("Soporte399.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    for k, v in report.items():
        for idx, d in v.items():
            print(
                k,
                idx,
                d["windows"],
                d["hands"],
                d.get("mae"),
                d.get("differences", {}).get("external392" if idx == "2" else "mix378"),
            )
