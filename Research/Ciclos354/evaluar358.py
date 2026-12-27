"""Análisis portátil de decisiones congeladas. Solo requiere las tablas y NumPy."""

import csv
import json
from collections import Counter, defaultdict

import numpy as np

from puntuacion358 import MODES, ROOT, read, score, summary

LIGHTS = ("estable", "inversa", "descenso", "rebote")


def blocks(rr):
    d = defaultdict(list)
    for r in rr:
        d[r["seed"]].append(r)
    out = []
    for g in d.values():
        g.sort(key=lambda r: (int(r["slot"]), LIGHTS.index(r["light"])))
        assert len(g) == 16
        for i in range(4):
            v = g[i * 4 : i * 4 + 4]
            assert {r["light"] for r in v} == set(LIGHTS)
            assert all(
                int(r["slot"]) == i and r["T"] == v[0]["T"] and bool(r["T"]) == (i < 2)
                for r in v
            )
        out.append(g)
    return out


def clocks(rr):
    hands = blocks(rr)
    pairs = [g for g in hands if all(r["valid"] == "True" for r in g[:8])]
    truth = np.array([[float(r["T"]) for r in g[:8]] for g in pairs]).reshape(-1, 2, 4)
    by = {}
    for name in ("t", "control", "clock", "constante"):
        y = (
            np.full_like(truth, 5.0)
            if name == "constante"
            else np.array(
                [[float(r["obs_" + name]) for r in g[:8]] for g in pairs]
            ).reshape(-1, 2, 4)
        )
        delta = y[:, 1] - y[:, 0]
        target = truth[:, 1] - truth[:, 0]
        drift = abs(y[:, :, 1:] - y[:, :, :1])
        by[name] = {
            "error": float(abs(y - truth).mean()),
            "drift": float(drift.mean()),
            "p95": float(np.percentile(drift, 95)),
            "correct": int((delta * target > 0).sum()),
            "changes": target.size,
            "sensitivity": float(abs(delta - target).mean()),
            "gain": float((delta * target).sum() / (target**2).sum()),
        }
    groups = []
    for g in hands:
        for i in range(4):
            a, b = g[int(g[0]["match"]) * 4 + i], g[8 + i]
            if a["valid"] == b["valid"] == "True":
                groups.append((a, b))

    def order(sub):
        return {
            "n": len(sub),
            **{
                k: sum(float(a["obs_" + k]) > float(b["obs_" + k]) for a, b in sub)
                for k in ("event", "hidden", "rank")
            },
        }

    return {
        "total": len(hands),
        "complete": len(pairs),
        "clocks": by,
        "pairs": order(groups),
        "slow": order([(a, b) for a, b in groups if float(a["T"]) >= 6]),
        "close": order([(a, b) for a, b in groups if float(b["limit"]) >= 0.895]),
    }


def bootstrap(rows, slow=False):
    strata = defaultdict(list)
    for g in blocks(rows):
        data = [r for r in g if not slow or float(r["T"] or 0) >= 6]
        a = np.array(
            [
                [
                    sum(r["stats"][m].get(k, 0) for r in data)
                    for k in ("joint", "valid", "false", "error")
                ]
                for m in MODES
            ]
        )
        strata[g[0]["bank"], g[0]["band"]].append(a)
    boot = np.zeros((10000, len(MODES), 4))
    rnd = np.random.default_rng(358)
    for k in sorted(strata):
        v = np.array(strata[k])
        boot += v[rnd.integers(len(v), size=(len(boot), len(v)))].sum(1)
    boot[:, :, 3] = np.divide(
        boot[:, :, 3],
        boot[:, :, 1],
        out=np.full_like(boot[:, :, 3], np.nan),
        where=boot[:, :, 1] > 0,
    )
    return {
        m: {
            key: np.nanpercentile(boot[:, i, j] - boot[:, 0, j], [2.5, 97.5]).tolist()
            for j, key in enumerate(("joint", "valid", "false", "mae"))
        }
        for i, m in enumerate(MODES)
        if i
    }


def report(data):
    out = {}
    for m in MODES:
        a = summary(data, m)
        a.update(
            given=sum(bool(r[m + "_t"]) for r in data),
            accurate8=sum(
                float(r["T"] or -1) >= 8
                and r[m + "_side"] == "1"
                and bool(r["stats"][m].get("valid"))
                for r in data
            ),
            newHands=len(
                {
                    r["seed"]
                    for r in data
                    if r["stats"][m].get("valid") and not r["base_t"]
                }
            ),
            hitHands=len({r["seed"] for r in data if r["stats"][m].get("joint")}),
            extraHits=sum(
                r["stats"][m].get("joint", 0) for r in data if not r["base_t"]
            ),
            newFPHands=len(
                {
                    r["seed"]
                    for r in data
                    if r["stats"][m].get("false")
                    and not r["stats"]["base"].get("false")
                }
            ),
        )
        out[m] = a
    return out


def assess(groups, m):
    results = {}
    for name in ("examen", "replica", "historia"):
        a = groups[name][m]
        results["seguridad_" + name] = not (
            a["added_false"] + a["added_under"] + a["added_over"]
        )
    for name in ("examen", "replica"):
        a = groups["lentos_" + name]
        b, c = a["base"], a[m]
        results["lentos_" + name] = bool(
            b["valid"] > 0
            and c["valid"] > b["valid"]
            and c["joint"] > b["joint"]
            and c["mae"] < b["mae"]
        )
    fresh = groups["nuevo"]
    results["utiles"] = fresh[m]["joint"] >= max(
        fresh[j]["joint"] for j in ("base", "mezcla")
    )
    results["cumple"] = all(results.values())
    return results


def safety(rows):
    entries = []
    for r in rows:
        flags = {
            m: next(
                (
                    flag
                    for flag in ("early", "controlFP", "under", "over")
                    if r["stats"][m].get(flag)
                ),
                "",
            )
            for m in MODES
        }
        if any(flags.values()):
            entries.append(
                {
                    k: r[k]
                    for k in (
                        "key",
                        "seed",
                        "bank",
                        "T",
                        "case",
                        "limit",
                        "light",
                        "contrast",
                        "route",
                    )
                }
                | flags
            )
    with (ROOT / "Alarmas358.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(entries[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(entries)


def prolonged(rows):
    rr = [r for r in rows if r["valid"] == "True"]
    out = {}
    for k in ("late8", "low8", "clock"):

        def positive(r, k=k):
            return float(r["obs_" + k]) >= (8 if k == "clock" else 0)

        def group(label):
            return [
                r
                for r in rr
                if (
                    "control"
                    if not r["T"]
                    else "larga"
                    if float(r["T"]) >= 8
                    else "corta"
                )
                == label
            ]

        out[k] = {
            label: [sum(positive(r) for r in group(label)), len(group(label))]
            for label in ("control", "larga", "corta")
        }
    return out


def main():
    sizes = {"examen": 640, "replica": 320, "regresion": 500, "adicional": 160}
    data = {k: read(k.capitalize() + "358.csv") for k in sizes}
    ids = set()
    keys = set()
    for name, rr in data.items():
        assert len(rr) == sizes[name]
        assert ids.isdisjoint(r["seed"] for r in rr)
        ids.update(r["seed"] for r in rr)
        for r in rr:
            assert r["key"] not in keys and r["bank"] == name
            keys.add(r["key"])
            r["stats"] = {m: score(r, m) for m in MODES}
            for m in ("mezcla", "selector"):
                assert bool(r[m + "_t"]) == bool(r["base_t"])
                assert r[m + "_at"] == r["base_at"] and r[m + "_side"] == r["base_side"]
            if r["base_t"]:
                assert r["selector_t"] == r["principal_t"] == r["amplia_t"]
            assert not r["filtro_t"] or r["filtro_t"] == r["principal_t"]
    new = data["examen"] + data["replica"]
    history = data["regresion"] + data["adicional"]
    safety(new + history)
    groups = {**data, "nuevo": new, "historia": history}
    for name in ("examen", "replica", "nuevo", "historia"):
        rr = groups[name]
        groups["lentos_" + name] = [r for r in rr if float(r["T"] or 0) >= 6]
        for j, (lo, hi) in enumerate(
            [(0, 3), (3, 6), (6, 7.5), (7.5, 8), (8, 10), (6, 8)]
        ):
            groups[f"{name}_{j}"] = [
                r for r in rr if r["T"] and lo <= float(r["T"]) < hi
            ]
    for key in (*LIGHTS, "origen", "hill", "doble", "detenida", "nula"):
        groups[key] = [r for r in new if key in (r["light"], r["case"], r["family"])]
        groups["lentos_" + key] = [r for r in groups[key] if float(r["T"] or 0) >= 6]
    for key in ("True", "False"):
        groups["guante" + key] = [r for r in new if r["glove"] == key]
    for name in ("examen", "replica"):
        for k in LIGHTS:
            groups[name + k] = [r for r in data[name] if r["light"] == k]
    g = {k: report(rr) for k, rr in groups.items()}
    report_data = {
        "groups": g,
        "clocks": {k: clocks(groups[k]) for k in ("examen", "replica", "nuevo")},
        "bootstrap": {k: bootstrap(new, k == "lentos") for k in ("todos", "lentos")},
        "long8": prolonged(new),
        "gate": {m: assess(g, m) for m in MODES[2:]},
        "routes": {
            k: dict(
                Counter(r["route"] for r in groups[k] if r["T"] and not r["base_t"])
            )
            for k in ("nuevo", "lentos_nuevo")
        },
        "choices": dict(Counter(r["choice"] for r in new if r["T"] and r["base_t"])),
    }
    (ROOT / "Resultados358.json").write_text(
        json.dumps(report_data, allow_nan=False, indent=2) + "\n"
    )
    return report_data


if __name__ == "__main__":
    print(main()["gate"])
