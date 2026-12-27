"""Evaluación emparejada, con unidad de remuestreo en la mano, no en la película."""

import csv
from collections import Counter

import numpy as np
from capas66 import save, sha
from evaluar61 import score, stats

from bancos75 import HERE, NEW  # isort: skip
from base74 import DEV
from politica75 import FROZEN, decide, verify

from predecir75 import cached
from referencia75 import NAMES, PRIOR


def evaluate(g):
    cases = cached(g)
    for r in cases:
        old = r["event"]
        new, why = decide(old, r["q"], r["x"], r["d"])
        if old:
            assert new and new["at"] == old["at"] and new["onset"] == old["onset"]
        if new:
            assert 0 < new["t90"] <= 10 and new["at"] >= new["onset"]
        r.update(new=new, why=why)
        r["74B"] = score(r, old)
        r["75"] = score(r, new)
    return cases


def interval(rows):
    hands = {}
    for r in rows:
        z = hands.setdefault((r["group"], r["seed"]), np.zeros(7))
        old, new = r["74B"], r["75"]
        z += [
            int(r["T"] is not None),
            old["valid"],
            new["valid"],
            old["hit"],
            new["hit"],
            old["error"] or 0,
            new["error"] or 0,
        ]
    a = np.stack(list(hands.values()))
    rng = np.random.default_rng(750118)
    # Muestreo de 10.000 réplicas con sustitución.
    d = np.concatenate(
        [a[rng.integers(0, len(a), (200, len(a)))].sum(1) for _ in range(50)]
    )
    t, b, c, x, y, v, w = d.T

    def ci(z):
        return np.quantile(z, [0.025, 0.975]).tolist() if len(z) else None

    mask = (b > 0) & (c > 0)
    return dict(
        hands=len(a),
        coverage=ci((c - b) / t),
        yield_hits=ci((y - x) / t),
        precision=ci((y[mask] / c[mask]) - (x[mask] / b[mask])),
        mae=ci((w[mask] / c[mask]) - (v[mask] / b[mask])),
        maeSamples=int(mask.sum()),
    )


def report(rows, boot=False):
    def measure(k, seq):
        return stats([(r, r[k]) for r in seq])

    added = [r for r in rows if r["new"] and not r["event"]]
    out = {k: measure(k, rows) for k in ("74B", "75")}
    out.update(
        added=measure("75", added),
        revised=measure("75", [r for r in rows if r["event"]]),
        gained=sum(r["75"]["hit"] and not r["74B"]["hit"] for r in rows),
        lost=sum(r["74B"]["hit"] and not r["75"]["hit"] for r in rows),
        newFP=[r["key"] for r in added if r["75"]["fp"]],
        declined=dict(Counter(r["why"] for r in rows if not r["new"] and r["T"])),
    )
    if boot:
        out["interval95"] = interval(rows)
    return out


def split(rows, boot=False):
    return {
        k: report(
            [
                r
                for r in rows
                if (r["name"] if r["name"] in NAMES else "ordinarios") == k
            ],
            boot and k == "ordinarios",
        )
        for k in ("ordinarios", *NAMES)
    }


def export(r):
    v = {
        k: r[k]
        for k in (
            "group",
            "name",
            "key",
            "seed",
            "case",
            "mode",
            "glove",
            "start",
            "T",
            "why",
        )
    }
    for k in ("74B", "75"):
        v.update({f"{k}_{name}": item for name, item in r[k].items()})
    v.update(
        {k: r["new"].get(k) if r["new"] else None for k in ("onset", "at", "reviewAt")}
    )
    if r["d"]:
        d = r["d"]
        for k in ("clock", "weights", "error", "choices"):
            for i, x in enumerate(d[k]):
                v[f"{k}_{i}"] = x
        for k in ("t", "selected", "spread", "fail", "vote", "upper", "probability"):
            v[k] = d[k]
        v["detected"] = r["q"]["start"]
        for j, a in enumerate(d["trials"]):
            v[f"light{j}"] = a["t"]
            v[f"vote{j}"] = a["vote"]
    return v


def ablation(rows):
    # Tiempo condicional en todos los cruces con sensores, sin usar el permiso
    # de emitir. Estimula la comparación con un único reloj siempre sobre las mismas filas.
    out = {}
    for label, select in [
        ("todos", lambda r: True),
        ("comunes", lambda r: r["74B"]["valid"]),
        ("emitidos", lambda r: r["75"]["valid"]),
        ("rapidos", lambda r: r["T"] < 3),
        ("medios", lambda r: 3 <= r["T"] < 6),
        ("lentos", lambda r: r["T"] >= 6),
    ]:
        a = [r for r in rows if r["T"] and r["d"] and select(r)]
        if not a:
            continue
        t = np.array([r["T"] + r["start"] - r["q"]["start"] for r in a])
        ys = [r["d"] for r in a]
        clocks = np.stack([d["clock"] for d in ys])
        selected = np.array([d["selected"] for d in ys])
        best = np.argmin(np.abs(clocks - t[:, None]), 1)

        def error(u):
            e = abs(u - t)
            return dict(
                n=len(t),
                mae=float(np.mean(e)),
                bias=float(np.mean(u - t)),
                hit=int(sum(e < 0.5)),
            )

        out[label] = {
            k: error(clocks[:, j])
            for j, k in enumerate(("rapido", "medio", "lento", "general"))
        }
        out[label].update(
            media=error(clocks.mean(1)),
            mezcla=error(np.array([d["t"] for d in ys])),
            voto=error(clocks[np.arange(len(ys)), selected]),
            menorRiesgo=error(
                clocks[np.arange(len(ys)), np.argmin([d["error"] for d in ys], 1)]
            ),
            imposible=error(clocks[np.arange(len(ys)), best]),
            coincide=int((best == selected).sum()),
            frecuencias=np.bincount(selected, minlength=4).tolist(),
            predictedMAE=float(np.mean([d["fail"] for d in ys])),
        )
    return out


def main():
    verify()
    groups = {g: evaluate(g) for g in (*DEV, *PRIOR, *NEW)}
    allrows = sum(groups.values(), [])
    values = {k: split(rows, k in NEW) for k, rows in groups.items()}
    total = len(allrows)
    assert len(set((r["group"], r["name"], r["key"]) for r in allrows)) == total
    seeds = {g: {r["seed"] for r in group} for g, group in groups.items()}
    for g, (_, half) in NEW.items():
        assert len(seeds[g]) == 2 * half and all(
            seeds[g].isdisjoint(v) for k, v in seeds.items() if k != g
        )
        s = values[g]
        assert (
            s["ordinarios"]["75"]["crossings"] == 4 * half
            and s["ordinarios"]["75"]["controls"] == 8 * half
        )
        assert (
            s["reto"]["75"]["controls"] == 32 * half // 5
            and s["temprana"]["75"]["controls"] == 4 * half
        )
    a = sum([groups[g] for g in NEW], [])
    valid = [r for r in a if r["name"] not in NAMES]
    values.update(
        nuevas=split(a, True),
        historicas=split(sum((groups[g] for g in PRIOR), [])),
        desarrollo=split(sum((groups[g] for g in DEV), [])),
    )
    tags = {
        "guante": lambda r: r["glove"],
        "sinGuante": lambda r: not r["glove"],
        "rápido": lambda r: r["T"] < 3,
        "medio": lambda r: 3 <= r["T"] < 6,
        "lento": lambda r: r["T"] >= 6,
        "6a8": lambda r: 6 <= r["T"] < 8,
        "8+": lambda r: r["T"] >= 8,
    }
    categories = {
        k: report([r for r in valid if r["T"] and ok(r)]) for k, ok in tags.items()
    }
    ok = {}
    for g in NEW:
        x, y = [values[g]["ordinarios"][v] for v in ("74B", "75")]
        ok[g] = dict(
            coverage=y["valid"] > x["valid"],
            hits=y["hit"] > x["hit"],
            mae=y["mae"] <= x["mae"],
            precision=y["precision"] >= x["precision"],
        )
    safe = all(
        not q[k]["newFP"] for q in values.values() for k in ("ordinarios", *NAMES)
    )
    passed = safe and all(
        all(s[k] for k in ("coverage", "hits", "mae")) for s in ok.values()
    )
    results = dict(
        policy=sha(FROZEN),
        passed=passed,
        safety=safe,
        criteria=ok,
        groups=values,
        strata=categories,
    )
    save(HERE / "Resultados.json", results)
    save(
        HERE / "Relojes.json",
        {"nuevas": ablation(valid), **{g: ablation(groups[g]) for g in NEW}},
    )
    with (HERE / "Comparacion.csv").open("w", newline="") as f:
        records = [export(r) for r in allrows]
        w = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for r in records for k in r)),
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(records)
    print(total, ok, safe, passed, flush=True)
    for g in ("prueba75", "replica75", "nuevas", "historicas", "desarrollo"):
        print(
            g,
            [
                (k, s[k]["valid"], s[k]["hit"], s[k]["mae"], s[k]["fp"])
                for s in [values[g]["ordinarios"]]
                for k in ("74B", "75")
            ],
            [len(z["newFP"]) for z in values[g].values()],
            flush=True,
        )


if __name__ == "__main__":
    main()
