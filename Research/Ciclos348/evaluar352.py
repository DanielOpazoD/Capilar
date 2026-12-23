"""Auditoría reproducible sin redes, video ni dependencias históricas."""

import csv
import json
from collections import defaultdict

import numpy as np

from puntuacion352 import BANDS, MODES, ROOT, metrics, read, score

CLOCKS = ("anterior", "directa", "forma", "pareada", "fisica", "t", "lineal")


def distribution(v):
    x = np.asarray(v, dtype=float)
    return {
        "n": len(x),
        "mean": float(x.mean()),
        "mad": float(abs(x).mean()),
        "p95": float(np.percentile(abs(x), 95)),
        "later": int((x > 0).sum()),
        "within": int((abs(x) < 0.5).sum()),
    }


def samples(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["seed"]].append(r)
    blocks = []
    for group in groups.values():
        g = sorted(group, key=lambda r: int(r["slot"]))
        assert [int(r["slot"]) for r in g] == list(range(7))
        assert [r["case"] for r in g] == ["llega"] * 4 + ["detenida"] * 2 + ["nula"]
        assert g[0]["T"] == g[1]["T"] and g[2]["T"] == g[3]["T"]
        assert g[0]["T"] != g[2]["T"]
        assert all(
            float(r["contrast"]) == (1 if i % 2 == 0 else 3.25) for i, r in enumerate(g)
        )
        assert all(
            r["family"] == g[0]["family"]
            and r["start"] == g[0]["start"]
            and r["light"] == g[0]["light"]
            for r in g
        )
        blocks.append(g)
    return blocks


def audit_clocks(rows):
    hands = samples(rows)
    complete = [g[:4] for g in hands if all(r["valid"] == "True" for r in g[:4])]
    truth = np.array([[float(r["T"]) for r in group] for group in complete])
    assert len(complete) > 1 and np.allclose(truth[:, 0::2], truth[:, 1::2])
    by = {}
    for name in (*CLOCKS, "constante"):
        pred = (
            np.full(truth.shape, 5.0)
            if name == "constante"
            else np.array([[float(r["net_" + name]) for r in g] for g in complete])
        )
        slope = []
        for i in range(2):
            x = truth[:, i::2].ravel()
            y = pred[:, i::2].ravel()
            slope.append(
                {
                    "slope": float(np.polyfit(x, y, 1)[0]),
                    "spread": float(np.std(y) / np.std(x)),
                    "error": distribution(y - x),
                }
            )
        motion = pred[:, 2:] - pred[:, :2]
        target = truth[:, 2:] - truth[:, :2]
        drift = distribution((pred[:, 1::2] - pred[:, 0::2]).ravel())
        response = distribution((motion - target).ravel())
        by[name] = {
            "error": distribution((pred - truth).ravel()),
            "amplitude": drift,
            "sensitivity": response,
            "strata": slope,
            "direction": int(np.sum(motion * target > 0)),
            "gain": float(np.sum(target * motion) / np.sum(target * target)),
            "pDirection": float(np.mean(motion * target > 0)),
        }
    old, new = by["anterior"], by["t"]
    result = {
        "hands": len(hands),
        "complete": len(complete),
        "clocks": by,
        "invariance": new["amplitude"]["mad"] <= old["amplitude"]["mad"] * 0.5,
        "direction": new["pDirection"] >= 0.80,
        "sensitivity": new["sensitivity"]["mad"] < old["sensitivity"]["mad"],
        "mae": new["error"]["mad"] < old["error"]["mad"],
    }
    result["meets"] = all(
        result[k] for k in ("invariance", "direction", "mae", "sensitivity")
    )
    # Comparación de la evidencia entre recuperación y detención a T1, sin cruce en nulas.
    pairs = [
        (g[i], g[i + 4])
        for g in hands
        for i in [0, 1]
        if g[i]["obs_score"] and g[i + 4]["obs_score"]
    ]
    result["rank"] = {
        "n": len(pairs),
        "above": sum(float(a["obs_score"]) > float(b["obs_score"]) for a, b in pairs),
    }
    return result


def bootstrap(rr):
    blocks = defaultdict(list)
    for g in samples(rr):
        row = []
        for m in MODES:
            st = [r["stats"][m] for r in g]
            row.append(
                [
                    sum(v.get(k, 0) for v in st)
                    for k in ("joint", "valid", "false", "error")
                ]
            )
        blocks[g[0]["family"], g[0]["stratum"]].append(row)
    assert len(blocks) == 10
    rng = np.random.default_rng(352)
    var = np.zeros((10000, len(MODES), 4))
    for k in sorted(blocks):
        t = np.asarray(blocks[k], float)
        var += t[rng.integers(len(t), size=(len(var), len(t)))].sum(1)
    var[:, :, 3] = np.divide(
        var[:, :, 3],
        var[:, :, 1],
        out=np.full_like(var[:, :, 3], np.nan),
        where=var[:, :, 1] > 0,
    )
    return {
        m: {
            name: np.nanpercentile(var[:, i, k] - var[:, 0, k], [2.5, 97.5]).tolist()
            for k, name in enumerate(("joint", "valid", "false", "mae"))
        }
        for i, m in enumerate(MODES)
        if i
    }


def optical():
    data = read("Optica348.csv")
    assert len(data) == 400
    for x, y in zip(data[::2], data[1::2], strict=True):
        assert x["T"] == y["T"] and x["seed"] == y["seed"]
    results = {}
    for k in ("linear", "linearClipped", "log", "logClipped", "ideal"):
        pairs = [
            (a, b) for a, b in zip(data[::2], data[1::2], strict=True) if a[k] and b[k]
        ]
        result = distribution([float(b[k]) - float(a[k]) for a, b in pairs])
        for i in (0, 1):
            result[str(i)] = distribution(
                [float(r[k]) - float(r["T"]) for r in data[i::2] if r[k]]
            )
        results[k] = result
    results["maxOutside"] = max(
        max(float(r["outside"]), float(r["negative"])) for r in data
    )
    return results


def gate(groups, clock, m):
    checks = {}
    checks["safety"] = all(
        not any(groups[k][m][f] for f in ("added_false", "added_over", "added_under"))
        for k in ("nuevo", "historia")
    )
    for k in ("examen", "replica"):
        a, b = groups[k]["base"], groups[k][m]
        checks[k] = (
            b["mae"] is not None
            and b["mae"] < a["mae"]
            and b["joint"] > a["joint"]
            and b["valid"] >= a["valid"]
        )
    for k in ("nominal", "alta"):
        checks[k] = groups[k][m]["joint"] > groups[k]["base"]["joint"]
    checks["border"] = groups["b3"][m]["joint"] >= groups["b3"]["base"]["joint"]
    checks["clock"] = all(clock[k]["meets"] for k in ("examen", "replica"))
    return {**checks, "meets": all(checks.values())}


def main():
    sizes = {
        "examen": 420,
        "replica": 280,
        "regresion": 500,
        "adicional": 160,
        "desarrollo": 850,
    }
    by = {k: read(k.capitalize() + "352.csv") for k in sizes}
    seeds = set()
    keys = set()
    flags = []
    for name, data in by.items():
        assert len(data) == sizes[name]
        hands = {r["seed"] for r in data}
        assert not seeds & hands
        seeds.update(hands)
        for r in data:
            assert r["bank"] == name and r["key"] not in keys
            keys.add(r["key"])
            r["stats"] = {m: score(r, m) for m in MODES}
            assert r["mezcla_side"] == r["base_side"] and r["mezcla_at"] == r["base_at"]
            assert not r["filtro_t"] or r["filtro_t"] == r["mezcla_t"]
            assert not r["mezcla_t"] or r["mezcla_t"] == r["amplio_t"]
            assert 0 <= float(r["weight"]) <= 1
            tags = {
                m: next(
                    (
                        k
                        for k in ("controlFP", "early", "under", "over")
                        if r["stats"][m].get(k)
                    ),
                    "",
                )
                for m in MODES
            }
            if any(tags.values()):
                flags.append(
                    {
                        k: r[k]
                        for k in (
                            "bank",
                            "key",
                            "seed",
                            "case",
                            "family",
                            "T",
                            "light",
                            "limit",
                            "contrast",
                        )
                    }
                    | tags
                )
    fresh = by["examen"] + by["replica"]
    history = by["regresion"] + by["adicional"]
    groups = {**by, "nuevo": fresh, "historia": history}
    for name, value in (("nominal", 1.0), ("alta", 3.25)):
        for prefix in ("", "examen", "replica"):
            group = by[prefix] if prefix else fresh
            # El nulo se analiza aparte y no se atribuye a ninguna intensidad.
            groups[prefix + name] = [
                r
                for r in group
                if r["case"] != "nula" and float(r["contrast"]) == value
            ]
    for key in (
        "hill",
        "origen",
        "mixta",
        "inversa",
        "gradiente",
        "rebote",
        "detenida",
        "nula",
    ):
        groups[key] = [r for r in fresh if key in (r["family"], r["light"], r["case"])]
    for key in ("True", "False"):
        groups["glove" + key] = [r for r in fresh if r["glove"] == key]
    groups["primaria"] = [r for r in fresh if int(r["slot"]) not in (2, 3)]
    groups["secundaria"] = [r for r in fresh if int(r["slot"]) in (2, 3)]
    for i, (lo, hi) in enumerate(
        zip([0, 3, 6, 7.5, 8], [3, 6, 7.5, 8, 10], strict=True)
    ):
        groups[f"b{i}"] = [r for r in fresh if r["T"] and lo <= float(r["T"]) < hi]
    groups["lentos"] = [r for r in fresh if r["T"] and float(r["T"]) >= 6.0]
    out = {k: metrics(d) for k, d in groups.items()}
    clocks = {k: audit_clocks(groups[k]) for k in ("examen", "replica", "nuevo")}
    statistics = {
        "groups": out,
        "clocks": clocks,
        "optical": optical(),
        "names": BANDS,
        "bootstrap": {k: bootstrap(groups[k]) for k in ("examen", "replica", "nuevo")},
        "gate": {m: gate(out, clocks, m) for m in MODES[1:]},
        "applied": {
            k: sum(bool(r["T"]) and float(r["weight"]) > 0 for r in rr)
            for k, rr in groups.items()
        },
    }
    with (ROOT / "Alarmas352.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(flags[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(flags)
    (ROOT / "Resultados352.json").write_text(
        json.dumps(statistics, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    return statistics


if __name__ == "__main__":
    print(main()["gate"])
