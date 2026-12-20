"""Evaluación por identidad. Nunca retirar del denominador un video sin perfil."""

import csv
import json
from collections import Counter

import numpy as np
from evaluar61 import score, stats
from rasgos77 import describe

from banco81 import HERE
from datos81 import TEST, read, unpack
from inferir81 import device, load, predict
from politica81 import decide, policy
from selector81 import votes, weights
from sellar81 import verify
from tejido81 import physical

LABELS = ("79", "80C", "81")


def save(name, v):
    (HERE / name).write_text(
        json.dumps(v, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    )


def compare(rows):
    a = {k: stats([(r, r[k]) for r in rows]) for k in LABELS}
    a["newfp"] = [r["key"] for r in rows if r["81"]["fp"] and not r["80C"]["fp"]]
    a["added"] = stats(
        [(r, r["81"]) for r in rows if r["81"]["seconds"] and not r["80C"]["seconds"]]
    )
    common = [r for r in rows if r["81"]["valid"] and r["80C"]["valid"]]
    a["revised"] = sum(r["81"]["seconds"] != r["80C"]["seconds"] for r in common)
    a["maeCommon"] = (
        float(np.mean([r["81"]["error"] for r in common])) if common else None
    )
    return a


def success(z):
    ref, new = z["80C"], z["81"]
    return (
        not z["newfp"]
        and new["valid"] > ref["valid"]
        and new["hit"] > ref["hit"]
        and (
            ref["mae"] is None
            or new["mae"] <= ref["mae"]
            and new["precision"] >= ref["precision"]
        )
    )


def interval(items):
    by = {}
    for r in items:
        if r["T"] is None:
            continue
        s = by.setdefault(r["seed"], np.zeros(6))
        s += np.array(
            [
                1,
                r["81"]["valid"],
                r["80C"]["valid"],
                int(r["81"]["hit"]) - int(r["80C"]["hit"]),
                r["81"]["error"] or 0,
                r["80C"]["error"] or 0,
            ]
        )
    hands = np.stack(list(by.values()))
    rng = np.random.default_rng(810347)
    n, new, old, hit, e1, e0 = (
        hands[rng.integers(len(hands), size=(10000, len(hands)))].sum(1).T
    )
    defined = (new > 0) & (old > 0)

    def ci(x):
        return np.quantile(x, [0.025, 0.975]).tolist() if len(x) else None

    return dict(
        coverage=ci((new - old) / n),
        hits=ci(hit / n),
        mae=ci(e1[defined] / new[defined] - e0[defined] / old[defined]),
        drawsMAE=int(defined.sum()),
    )


def groups(rr):
    main = [r for r in rr if r["group"] != "inversion"]
    slow = [r for r in main if (r["T"] or 0) >= 6]
    assert (
        len(main) == 720
        and len(slow) == 120
        and sum(r["T"] is not None for r in main) == 240
    )
    assert len(rr) == 864 and len({r["seed"] for r in rr}) == 144
    assert len({r["key"] for r in rr}) == 864
    for name, base in zip(TEST, [3660001, 3661001, 3662001]):
        assert {r["seed"] for r in rr if r["group"] == name} == set(
            range(base, base + (24 if name == "inversion" else 60))
        )
    sets = dict(main=main, slow=slow)
    for g in TEST:
        sets[g] = [r for r in rr if r["group"] == g]
        sets[g + "Slow"] = [r for r in sets[g] if (r["T"] or 0) >= 6]
    for lo, hi in [(0, 3), (3, 6), (6, 8), (8, 10)]:
        sets[str(lo)] = [r for r in main if r["T"] and lo <= r["T"] < hi]
    for m in sorted({r["mode"] for r in main}):
        sets["mode_" + m] = [r for r in main if r["mode"] == m]
    for k in ("camera", "glove", "tissue", "exposure"):
        for m in sorted({str(r[k]) for r in main}):
            sets[k + "_" + m] = [r for r in main if str(r[k]) == m]
    return sets


def internal(records, p):
    rows = [r for r in records if r["idx"] is not None]
    t = np.array([r["T"] or 0 for r in rows])
    out = {}
    for k, i, j in [
        ("base", 0, 3),
        ("auxiliar", 3, 6),
        ("competencia", 6, 9),
        ("amplitud", 9, 12),
        ("ambas", 6, 12),
    ]:
        a = describe(p[[r["idx"] for r in rows], i:j].mean(1))
        err = abs(a[:, 1] - t)
        out[k] = dict(
            n=len(t),
            brier=float(np.mean((a[:, 0] - (t > 0)) ** 2)),
            mae=float(err[t > 0].mean()),
            slow=float(err[t >= 6].mean()),
            hits=int((err[t > 0] < 0.50).sum()),
        )
    return out


def placebo():
    rr, x = read(TEST[:2])
    # 13 sites projected onto adjacent shaft. Two remaining sites provide references.
    u = x[:, :, 135:].copy()
    p, e = predict(load(device()), u)
    q = p[:, 6:, -1].mean(1)
    return dict(
        profiles=len(q),
        meanCross=float(1 - q.mean()),
        aboveHalf=int((q < 0.5).sum()),
        above90=int((q < 0.1).sum()),
    )


def main():
    verify()
    rr, x, z, p, e = unpack("examen81")
    v = votes(z, p, e, physical(x), weights())
    for r in rr:
        i = r["idx"]
        a = None if i is None else v[i]
        new, reason = decide(r["base"], r["onset"], a, policy())
        assert r["base"] is None or new is not None
        assert not new or 0 < new["t90"] <= 10
        for k, event in zip(LABELS, (r["prior"], r["base"], new)):
            r[k] = dict(**score(r, event), at=event and event["at"])
        r["reason"] = reason
        if a is not None:
            r.update(
                candidate=float(a[0]), advantage=float(a[8]), residual=float(a[10])
            )
    subsets = groups(rr)
    result = {k: compare(s) for k, s in subsets.items()}
    result.update(
        ci=interval(subsets["main"]),
        ciSlow=interval(subsets["slow"]),
        reasons=dict(
            Counter(
                r["reason"]
                for r in subsets["main"]
                if r["T"] and r["81"]["seconds"] is None
            )
        ),
        internal={k: internal(subsets[k], p) for k in ("main", *TEST)},
        placebo=placebo(),
    )
    result["pass"] = (
        success(result["main"])
        and success(result["slow"])
        and not result["inversion"]["newfp"]
    )
    save("Resultados.json", result)
    with (HERE / "Comparacion.csv").open("w") as f:
        for i, r in enumerate(rr):
            line = {
                k: r.get(k)
                for k in (
                    "key",
                    "group",
                    "seed",
                    "camera",
                    "tissue",
                    "exposure",
                    "glove",
                    "mode",
                    "start",
                    "T",
                    "onset",
                    "reason",
                    "candidate",
                    "advantage",
                    "residual",
                )
            }
            for k in LABELS:
                line.update({k + "_" + s: b for s, b in r[k].items()})
            if not i:
                wr = csv.DictWriter(f, fieldnames=list(line))
                wr.writeheader()
            wr.writerow(line)
    print(result["main"], result["slow"], result["inversion"]["newfp"], flush=True)


if __name__ == "__main__":
    main()
