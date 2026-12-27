"""Una única calibración sin examen. Evaluación emparejada por identidad y evento."""

import csv
import json
import sys

import numpy as np
from evaluar61 import score, stats

from capas66 import HERE, OUT, ROOT, samples, save, sha
from inferir66 import WEIGHTS, recover
from veto66 import evidence, intercept

DEV = ("ajuste", "estable")
TEST = ("examen", "camara")
ORDER = (
    "concordancia",
    "remanente",
    "curva",
    "duda",
    "posterior",
    "pendiente",
    "sinCambio",
    "sinHuella",
    "interferencia",
    "destello",
    "sombra",
    "borde",
)


def records(name):
    rows = json.loads((ROOT / (name + ".json")).read_text())
    ref = json.loads((ROOT / (name + "-base.json")).read_text())
    output = []
    for j, (seed, models) in enumerate(recover(name, (1, 2))):
        for k in range(6):
            r = rows[6 * j + k]
            e = ref[6 * j + k]
            assert r["seed"] == seed and e["key"] == r["key"]
            event = e["event"]
            signals = {}
            if event is not None:
                m, q = [(a[k] + b[k]) * 0.5 for a, b in zip(*models)]
                ts = samples(r["fps"], round((r["start"] + 10) * r["fps"]) + 1) / r["fps"]
                assert len(ts) == len(m)
                signals = evidence(m, q, ts, event)
                assert all(np.isfinite(signals[t]) for t in ORDER)
            output.append((r, event, signals))
    assert len(output) == len(rows)
    return output


def manifest():
    parts = [
        HERE / v
        for v in [
            "veto66.py",
            "evaluar66.py",
            "inferir66.py",
            "referencia66.py",
            "red66.py",
            "banco66.py",
            "capas66.py",
            "Plan.md",
            "metricas66.py",
            "oraculo66.py",
        ]
    ]
    parts += [WEIGHTS / f"capas{i}.npz" for i in range(3)]
    return {p.name: sha(p) for p in parts}


def calibrate():
    data = sum((records(n) for n in DEV), [])
    cases = [(r, score(r, e), s) for r, e, s in data if e]
    candidates = []
    for key in ORDER:
        x = np.array([s[key] for _, _, s in cases])
        hit = np.array([v["hit"] for _, v, _ in cases])
        valid = np.array([v["valid"] for _, v, _ in cases])
        fp = np.array([v["fp"] for _, v, _ in cases])

        def threshold(mask):
            n = int(mask.sum())
            return float(np.sort(x[mask])[int(np.ceil(n * 0.975)) - 1])

        limit = max(threshold(valid), threshold(hit))
        hold = x > limit
        persons = {r["seed"] for (r, _, _), m in zip(cases, hold & fp) if m}
        candidates.append(
            dict(
                feature=key,
                above=limit,
                removed=int((fp & hold).sum()),
                lostValid=int((valid & hold).sum()),
                lostHit=int((hit & hold).sum()),
                affected=len(persons),
            )
        )
    candidate = max(
        candidates, key=lambda d: (d["affected"], d["removed"], -d["lostHit"], -d["lostValid"])
    )
    if not candidate["removed"]:
        candidate = candidates[0]
    result = dict(
        policy=candidate,
        candidates=candidates,
        sources=manifest(),
        development=dict(
            names=list(DEV),
            hands=len({r["seed"] for r, e, s in data}),
            total=len(data),
            valid=int(valid.sum()),
            hit=int(hit.sum()),
            fp=int(fp.sum()),
        ),
    )
    path = HERE / "Politica.json"
    if path.exists():
        assert result == json.loads(path.read_text()), "Política ya congelada"
    else:
        save(path, result)
    print(result["development"], candidate, flush=True)


def interval(r):
    hands = sorted({v["seed"] for v in r})
    bins = {}
    for v in r:
        a = bins.setdefault(v["seed"], np.zeros((2, 6)))
        for i, k in enumerate(("base", "red")):
            a[i] += [
                v["T"] is not None,
                v["T"] is None,
                v[k]["valid"],
                v[k]["hit"],
                v[k]["fp"],
                v[k]["error"] or 0.0,
            ]
    x = np.stack([bins[i] for i in hands])
    b = np.random.default_rng(66072).integers(0, len(x), (10000, len(x)))
    t = x[b].sum(1)

    def diff(num, den):
        a = t[:, :, num] / np.maximum(t[:, :, den], 1)
        return np.quantile(a[:, 1] - a[:, 0], [0.025, 0.975]).tolist()

    return dict(
        coverage=diff(2, 0),
        hits=diff(3, 0),
        fpPerControl=diff(4, 1),
        mae=diff(5, 2),
        handsWithFP=[int((x[:, j, 4] > 0).sum()) for j in range(2)],
        handsWithHitLoss=int((x[:, 0, 3] > x[:, 1, 3]).sum()),
    )


def summarize(data, policy):
    allrows = []
    kept = 0
    removed = []
    for r, e, s in data:
        new = intercept(e, s, policy)
        if new is not None:
            assert new == e
            kept += 1
        before = score(r, e)
        after = score(r, new)
        assert not after["fp"] or before["fp"]
        assert not after["valid"] or before["valid"]
        if e and not new:
            removed.append(
                dict(seed=r["seed"], case=r["case"], score=float(s[policy["feature"]]), before=before)
            )
        row = {
            k: r[k]
            for k in (
                "seed",
                "key",
                "sha",
                "condition",
                "glove",
                "case",
                "law",
                "shadow",
                "crf",
                "T",
                "start",
                "fps",
                "release",
                "auto",
                "fingers",
                "reason",
            )
        }
        row.update(
            base=before,
            red=after,
            at=e["at"] if e else None,
            onset=e["onset"] if e else None,
            risk=s.get(policy["feature"]),
            held=bool(e and not new),
        )
        allrows.append(row)

    def groups(items):
        return {a: stats([(v, v[a]) for v in items]) for a in ("base", "red")}

    total = groups(allrows)
    a, b = total["base"], total["red"]
    result = dict(
        total=total,
        hands=len(set(v["seed"] for v in allrows)),
        identical=kept,
        held=removed,
        interval=interval(allrows),
    )
    for region in ("rapido", "medio", "lento", "nulo", "detenido", "contacto", "giro", "usual"):
        subset = [v for v in allrows if region in (v["condition"], v["case"])]
        if subset:
            result[region] = groups(subset)
    for k, val in zip(("guante", "sinGuante"), (True, False)):
        result[k] = groups([v for v in allrows if v["glove"] == val])
    result["pass"] = bool(
        a["fp"] > b["fp"]
        and b["hit"] >= 0.95 * a["hit"]
        and b["valid"] >= 0.95 * a["valid"]
        and b["mae"] is not None
        and b["mae"] <= a["mae"] + 0.02
    )
    return result, allrows


def evaluate(name):
    config = json.loads((HERE / "Politica.json").read_text())
    assert config["sources"] == manifest()
    values = records(name)
    result, rows = summarize(values, config["policy"])
    save(ROOT / (name + "-resultado.json"), result)
    save(ROOT / (name + "-lecturas.json"), rows)

    def flat(v):
        a = {k: w for k, w in v.items() if k not in ("base", "red")}
        for key in ("base", "red"):
            a.update({key + "_" + k: w for k, w in v[key].items()})
        return a

    with (OUT / (name + ".csv")).open("w", encoding="utf-8-sig") as f:
        c = csv.DictWriter(f, list(flat(rows[0])))
        c.writeheader()
        c.writerows(flat(v) for v in rows)
    print(name, result["total"], result["pass"], flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "congelar":
        calibrate()
    else:
        for name in sys.argv[1:]:
            evaluate(name)
