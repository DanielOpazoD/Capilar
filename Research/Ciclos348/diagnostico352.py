"""Diagnósticos complementarios. No seleccionan redes ni límites de decisión."""

import json
from collections import Counter, defaultdict

import numpy as np

from evaluar352 import samples
from puntuacion352 import MODES, ROOT, metrics, read, score


def barriers(rows):
    counts = defaultdict(Counter)
    for r in rows:
        for label in [
            "recuperacion" if r["T"] else "control",
            "lenta" if r["T"] and float(r["T"]) >= 6 else None,
        ]:
            if not label:
                continue
            c = counts[label]
            c["intentos"] += 1
            if r["base_t"]:
                c["admitido"] += 1
                if float(r["weight"]) > 0:
                    c["ajustado"] += 1
                if score(r, "base").get("false"):
                    c["alarma"] += 1
            elif r["valid"] != "True":
                c["sin_perfil"] += 1
            elif r["supported"] != "True":
                c["sin_apoyo"] += 1
            elif r["eligible"] != "True":
                c["sin_calidad"] += 1
            elif not r["amplio_t"]:
                c["sin_evidencia"] += 1
            else:
                c["adicional"] += 1
    for v in counts.values():
        assert (
            sum(
                v[k]
                for k in (
                    "admitido",
                    "sin_perfil",
                    "sin_apoyo",
                    "sin_calidad",
                    "sin_evidencia",
                    "adicional",
                )
            )
            == v["intentos"]
        )
    return counts


def projected(rows):
    # Respetar mano completa, banco, franja primaria y familia.
    hands = [g[:4] for g in samples(rows) if all(r["valid"] == "True" for r in g[:4])]
    groups = defaultdict(list)
    for i, g in enumerate(hands):
        r = g[0]
        groups[r["bank"], r["stratum"], r["family"]].append(i)
    rng = np.random.default_rng(35201)
    idx = np.column_stack([rng.choice(v, (10000, len(v))) for v in groups.values()])
    idx = np.vstack([np.arange(len(hands)), idx])

    def arr(name):
        return np.asarray([[float(r[name]) for r in h] for h in hands])

    def report(a):
        return [float(a[0]), *np.percentile(a[1:], [2.5, 97.5]).tolist()]

    def avg(x):
        return np.mean(x.mean(1)[idx], 1)

    def slope(x, y):
        return (avg(x * y) - avg(x) * avg(y)) / (avg(x * x) - avg(x) ** 2)

    x = arr("T")
    out = {"hands": len(hands)}
    maes = []
    for name in ["anterior", "t"]:
        z = arr("net_" + name)
        delta = z[:, 1::2] - z[:, ::2]
        maes.append(avg(abs(z - x)))
        out[name] = {
            "slope1": report(slope(x[:, ::2], z[:, ::2])),
            "slope325": report(slope(x[:, 1::2], z[:, 1::2])),
            "signed": report(avg(delta)),
            "drift": report(avg(abs(delta))),
            "driftPerSecond": report(slope(x[:, ::2], delta)),
            "mae": report(maes[-1]),
        }
    out["deltaMAE"] = report(maes[1] - maes[0])
    return out


def light_control(rows):
    direct = {r["key"]: r for r in rows if r["light"] == "inversa"}
    flat = read("SinRampa352.csv")
    assert len(direct) == len(flat) == 112 and set(direct) == {r["key"] for r in flat}
    assert len({r["seed"] for r in flat}) == 16
    for r in flat:
        a = direct[r["key"]]
        assert r["shaOriginal"] == a["sha"] != r["sha"]
        assert all(
            r[k] == a[k]
            for k in ("seed", "T", "start", "crf", "case", "contrast", "limit")
        )
        assert r["clockOriginal"] == a["net_t"]
    common_keys = {
        r["key"] for r in flat if r["T"] and r["clock"] and r["clockOriginal"]
    }
    out = {}
    for key, group, field, route in [
        ("original", list(direct.values()), "net_t", "routeOriginal"),
        ("flat", flat, "clock", "route"),
    ]:
        keep = []
        for r in group:
            r["stats"] = {k: score(r, k) for k in MODES}
            if r["key"] in common_keys:
                keep.append(abs(float(r[field]) - float(r["T"])))
        out[key] = {
            "readers": metrics(group),
            "common": len(keep),
            "mae": float(np.mean(keep)),
            "within": sum(e < 0.5 for e in keep),
            "profiles": sum(bool(r["T"] and r[field]) for r in group),
            "routes": Counter(r[route] for r in flat if r["T"]),
        }
    return out


def main():
    data = read("Examen352.csv") + read("Replica352.csv")
    stats = {
        "steps": barriers(data),
        "paired": projected(data),
        "light": light_control(data),
    }
    (ROOT / "Diagnostico352.json").write_text(
        json.dumps(stats, indent=2, allow_nan=False) + "\n"
    )
    return stats


if __name__ == "__main__":
    main()
