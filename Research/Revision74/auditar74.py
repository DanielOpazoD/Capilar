"""Auditoría independiente sobre los archivos de salida, sin acceso a las redes ni a los MP4."""

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def read(source):
    with source.open() as f:
        yield from csv.DictReader(f)


def flag(s):
    assert s in ("True", "False", "1", "0")
    return s in ("True", "1")


def audit():
    reference = HERE.parent / "Trayectorias73" / "ComparacionB.csv"
    prior = {(r["cohorte"], r["serie"], r["id"]): r for r in read(reference)}
    past = len(prior)
    groups = defaultdict(set)
    videos = Counter()
    counts = defaultdict(Counter)
    results = json.loads((HERE / "ResultadosB.json").read_text())
    seen = set()
    vetoed = {}
    for series in ("mixto", "lento", "confirmacion"):
        for name in ("examen", "replica"):
            raw = HERE.parents[1] / "build/r74/series" / f"{series}-{name}.json"
            for r in json.loads(raw.read_text()):
                if r["q"] is not None:
                    vetoed[r["key"]] = r["q"]["start"] + 9.9
    duration = 0.0
    for row in read(HERE / "ComparacionB.csv"):
        g = row["group"]
        key = (g, row["name"], row["key"])
        assert key not in seen
        seen.add(key)
        if g in ("historico", "inicial", "segunda", "examen", "repite", "repite2"):
            old = prior.pop(key)
            t = row["73B_seconds"]
            assert bool(t) == bool(old["t90_73B"])
            if t:
                duration = max(duration, abs(float(t) - float(old["t90_73B"])))
            for name, lab in (
                ("valid", "valida"),
                ("fp", "fp"),
                ("early", "prematura"),
                ("hit", "acierto"),
            ):
                assert flag(row["73B_" + name]) == flag(old[lab + "_73B"])
        if g not in ("mixto", "lento", "confirmacion"):
            continue
        seed = int(row["seed"])
        groups[g].add(seed)
        aux = "stress" if row["name"] == "reto" else "main"
        videos[g, aux] += 1
        truth = float(row["T"]) if row["T"] else None
        if truth:
            assert 1.25 <= truth <= 9.5
        for label in ("73B", "73R", "74A", "74"):
            d = counts[g, aux, label]
            event = row[label + "_seconds"]
            correct = (
                bool(event)
                and bool(truth)
                and float(row["at"] or vetoed[row["key"]]) + 1.0e-7
                >= float(row["start"]) + truth
            )
            false = bool(event) and not correct
            assert correct == flag(row[label + "_valid"]) and false == flag(
                row[label + "_fp"]
            )
            hit = correct and abs(float(event) - truth) < 0.50
            assert hit == flag(row[label + "_hit"])
            d.update(valid=int(correct), fp=int(false), hit=int(hit))
            if correct:
                assert math.isclose(
                    float(row[label + "_error"]),
                    abs(float(event) - truth),
                    abs_tol=1e-7,
                )
        assert (
            bool(row["73B_seconds"])
            <= bool(row["74_seconds"])
            <= bool(row["74A_seconds"])
        )
        if row["74_seconds"]:
            assert row["74A_seconds"] == row["74_seconds"]
        if row["73B_seconds"]:
            assert row["73R_seconds"]
    assert not prior and duration < 1.0e-4
    for (g, stage, ver), d in counts.items():
        assert all(results[g][stage][ver][k] == n for k, n in d.items())
    assert sum(map(len, groups.values())) == len(set.union(*groups.values())) == 600
    for g, n in (("mixto", 320), ("lento", 160), ("confirmacion", 120)):
        assert len(groups[g]) == n
        assert videos[g, "main"] == 6 * n and videos[g, "stress"] == 16 * n // 5
    return {
        "rows": len(seen),
        "matched73": past,
        "maxChange73": duration,
        "independentHands": {k: len(v) for k, v in groups.items()},
        "recomputed": sum(videos.values()),
    }


def paired():
    root = HERE.parents[1] / "build/r74"
    rows = [
        r
        for f in sorted(root.glob("pares-*.json"))
        if f.stem.startswith(("pares-lento-", "pares-mixto-"))
        for r in json.loads(f.read_text())
    ]
    assert len(rows) == 960
    sets = {
        "todos": rows,
        "rapidos": [r for r in rows if r["T"] < 5.5],
        "intermedios": [r for r in rows if 5.5 <= r["T"] < 6],
        "lentos": [r for r in rows if r["T"] >= 6],
        "bajaAmplitud": [r for r in rows if r["factor"] == 0.62],
    }
    out = {}
    with np.load(root / "banco74.npz", allow_pickle=False) as f:
        labels = f["entrena_label"]
        clock = float(np.median(labels[labels[:, 1] == 1, 2]))
    for name, v in sets.items():
        a = defaultdict(lambda: np.zeros(4))
        for r in v:
            e = abs(np.array(r["times"]) - r["T"])
            a[r["seed"]] += [
                1,
                int(r["rank"][1]) - int(r["rank"][0]),
                e[1] - e[0],
                int(e[1] < 0.5) - int(e[0] < 0.5),
            ]
        data = np.stack(list(a.values()))
        rng = np.random.default_rng(743)
        draws = np.concatenate(
            [
                data[rng.integers(len(data), size=(200, len(data)))].sum(1)
                for _ in range(50)
            ]
        )

        def bounds(i, k=1.0, draws=draws):
            return np.quantile(k * draws[:, i] / draws[:, 0], [0.025, 0.975]).tolist()

        reference = np.array([r["T"] for r in v])
        durations = np.stack([r["times"] for r in v])
        difference = durations - reference[:, None]
        rank = np.stack([r["rank"] for r in v])
        out[name] = {
            "constantClock": clock,
            "constantMAE": float(abs(reference - clock).mean()),
            "bias": difference.mean(0).tolist(),
            "forcedMAE": abs(difference).mean(0).tolist(),
            "ordered": rank.sum(0).tolist(),
            "only73": int((rank[:, 0] & ~rank[:, 1]).sum()),
            "only74": int((~rank[:, 0] & rank[:, 1]).sum()),
            "hands": len(data),
            "pairs": len(v),
            "order_pp": bounds(1, 100),
            "mae": bounds(2),
            "hits_pp": bounds(3, 100),
        }
    return out


def same_cases():
    out = {}
    for k in ("nuevas", "confirmacion"):
        groups = ("mixto", "lento") if k == "nuevas" else ("confirmacion",)
        first = [
            r
            for r in read(HERE / "ComparacionB.csv")
            if r["group"] in groups and flag(r["73B_valid"])
        ]
        parts = {"todos": first}
        for lo, hi in ((0, 5.5), (5.5, 6), (6, 7.5), (7.5, 10)):
            for fast in (True, False):
                parts[f"{lo}-{hi}/" + ("corta" if fast else "larga")] = [
                    r
                    for r in first
                    if lo <= float(r["T"]) < hi
                    and (float(r["73B_seconds"]) < 5.5) == fast
                ]
        out[k] = {}
        for part, rows in parts.items():
            if not rows:
                continue
            e = np.array(
                [
                    [
                        float(r[z + "_seconds"]) - float(r["T"])
                        for z in ("73B", "73R", "74")
                    ]
                    for r in rows
                ]
            )
            out[k][part] = {
                "n": len(rows),
                "mae": abs(e).mean(0).tolist(),
                "bias": e.mean(0).tolist(),
                "hits": (abs(e) < 0.5).sum(0).tolist(),
            }
    return out


if __name__ == "__main__":
    (HERE / "Auditoria.json").write_text(
        json.dumps(
            {**audit(), "intervals": paired(), "same": same_cases()},
            allow_nan=False,
            indent=2,
        )
        + "\n"
    )
