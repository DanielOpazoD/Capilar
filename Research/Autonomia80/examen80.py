"""Evaluación cerrada con los originales como unidad principal."""

import csv
import json
import sys
from collections import Counter, defaultdict

import numpy as np
from evaluar61 import score, stats
from rasgos77 import describe

from capas80 import appearance
from experto80 import accept, propose
from inferir80 import HERE, HOME, device, load, predict, sha, torch
from previo80 import rows

LABELS = ("79", "denso", "80")


def save(name, x):
    (HERE / name).write_text(
        json.dumps(x, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
    )


def stamp():
    files = list(HERE.glob("*.py")) + [
        HERE / n
        for n in (
            "Plan.md",
            "Politica.json",
            "Entrenamiento.json",
            "experto.npz",
            "entorno.sh",
        )
    ]
    files += list((HERE / "pesos").glob("*.npz"))
    return {str(f.relative_to(HERE)): sha(f) for f in sorted(files)}


def verify():
    if stamp() != json.loads((HERE / "Sello.json").read_text()):
        raise ValueError("El lector no coincide con el sello de esta ronda")


def data():
    records = []
    signals = []
    for g in ("examen", "replica", "optica", "luzlenta"):
        for item in rows(g):
            r = {k: item[k] for k in ("seed", "key", "glove", "T", "mode", "start")}
            r.update(group=g, paired=item.get("paired"), arm=item.get("arm"))
            with np.load(HOME / "raw" / (r["key"] + ".npz")) as d:
                assert d["digest"].item() == item["sha"]
                prior = dict(zip(("t90", "onset", "at"), d["event"].tolist())) or None
                r.update(
                    old=prior,
                    idx=None,
                    onset=float(d["start"]),
                    priorReason=d["reason"].item(),
                )
                if d["x"].size:
                    r["idx"] = len(signals)
                    signals.append(d["x"])
            records.append(r)
    assert len({r["key"] for r in records}) == len(records) == 940
    return records, np.stack(signals)


def rates(rr):
    out = {l: stats([(r, r[l]) for r in rr]) for l in LABELS}
    out["newfp"] = sum(r["80"]["fp"] and not r["79"]["fp"] for r in rr)
    out["common"] = sum(r["79"]["valid"] and r["80"]["valid"] for r in rr)
    out["new"] = stats(
        [(r, r["80"]) for r in rr if not r["old"] and r["80"]["seconds"] is not None]
    )
    return out


def bootstrap(rr):
    counts = defaultdict(lambda: np.zeros(3))
    for r in rr:
        if r["T"]:
            counts[r["seed"]] += np.array(
                [r["80"][k] - r["79"][k] for k in ("valid", "hit")] + [1]
            )
    samples = np.stack(list(counts.values()))
    rng = np.random.default_rng(8015)
    draws = samples[rng.integers(len(samples), size=(10000, len(samples)))].sum(1)
    return np.quantile(draws[:, :2] / draws[:, 2:], [0.025, 0.975], axis=0).T.tolist()


def rebound(rr, lookup):
    pairs = []
    for r in rr:
        a = lookup[r["paired"]]
        assert a["T"] == r["T"] and a["seed"] == r["seed"]
        pair = sorted((a, r), key=lambda x: x["mode"] == "rebote")
        assert [q["mode"] for q in pair] == ["completa", "rebote"]
        pairs.append(pair)
    out = {}
    for l in LABELS:
        dates = [
            abs(a[l]["seconds"] - b[l]["seconds"])
            for a, b in pairs
            if a[l]["valid"] and b[l]["valid"]
        ]
        counts = [
            sum(p[i][l][k] for p in pairs) for k in ("valid", "hit") for i in (0, 1)
        ]
        out[l] = dict(
            n=len(pairs),
            without=counts[0],
            withRebound=counts[1],
            hitWithout=counts[2],
            hitWith=counts[3],
            common=len(dates),
            changed=counts[0] + counts[1] - 2 * len(dates),
            shift=sum(d >= 0.20 for d in dates),
            max=max(dates, default=None),
        )
    return out


def internal(rr, p):
    sel = [r for r in rr if r["idx"] is not None]
    q = p[[r["idx"] for r in sel]]
    t = np.array([r["T"] or 0 for r in sel])
    out = []
    for j in range(9):
        z = describe(q[:, [j, j + 9]].mean(1))
        error = abs(z[:, 1] - t)
        out.append(
            dict(
                index=j,
                brier=float(np.mean((z[:, 0] - (t > 0)) ** 2)),
                n=len(sel),
                mae=float(error[t > 0].mean()),
                slow=float(error[t >= 6].mean()),
                hit=int((error[t > 0] < 0.5).sum()),
                positives=int((t > 0).sum()),
            )
        )
    return out


def stability(variants, lookup, p):
    # Both copies must have a profile. Keep failures in admission counts above.
    pairs = [(lookup[r["paired"]], r) for r in variants]
    usable = [(a, b) for a, b in pairs if a["idx"] is not None and b["idx"] is not None]
    ids = np.array([[a["idx"], b["idx"]] for a, b in usable])
    clocks = []
    for j in range(9):
        vals = describe(p[:, [j, j + 9]].mean(1))
        delta = abs(vals[ids[:, 0]] - vals[ids[:, 1]])
        clocks.append(
            dict(
                index=j,
                meanProbabilityShift=float(delta[:, 0].mean()),
                meanTimeShift=float(delta[:, 1].mean()),
                over=int((delta[:, 1] >= 0.2).sum()),
            )
        )
    return dict(
        profiles=len(usable),
        onsetChanged=sum(a["onset"] != b["onset"] for a, b in usable),
        branches=clocks,
    )


def passes(t):
    a, b = t["79"], t["80"]
    return (
        b["valid"] > a["valid"]
        and b["hit"] > a["hit"]
        and (
            a["mae"] is None
            or (b["mae"] <= a["mae"] and b["precision"] >= a["precision"])
        )
        and not t["newfp"]
    )


def evaluate():
    verify()
    rr, x = data()
    p = predict(load(device()), x)
    z = propose(p, appearance(x))
    rule = json.loads((HERE / "Politica.json").read_text())
    for r in rr:
        i = r["idx"]
        v = None if i is None else z[i]
        e, why = accept(r["onset"], v, rule)
        r.update(
            reason=why,
            confidence=None if v is None else float(v[1]),
            guess=None if v is None else float(v[0]),
        )
        for label, event in zip(LABELS, (r["old"], e, r["old"] or e)):
            r[label] = dict(**score(r, event), at=event and event["at"])
        assert not r["old"] or r["79"] == r["80"]
    main = [r for r in rr if not r["paired"]]
    slow = [r for r in main if (r["T"] or 0) >= 6]
    variants = [r for r in rr if r["paired"] and not r["arm"]]
    lookup = {r["key"]: r for r in main}
    assert (len(main), len(slow), len(variants)) == (600, 100, 148)
    groups = dict(total=main, slow=slow, rebote=variants, all=rr)
    for g in ("examen", "replica"):
        groups[g] = [r for r in main if r["group"] == g]
        groups[g + "Slow"] = [r for r in slow if r["group"] == g]
    for k in ("codec", "normal", "estres"):
        groups[k] = [r for r in rr if r["arm"] == k]
        groups[k + "Slow"] = [r for r in groups[k] if r["group"] == "luzlenta"]
    groups["cameraBase"] = [lookup[r["paired"]] for r in groups["codec"]]
    for lo, hi in [(0, 3), (3, 6), (6, 8), (8, 10)]:
        groups[str(lo)] = [r for r in main if r["T"] and lo <= r["T"] < hi]
    for glove in (False, True):
        groups["glove" + str(glove)] = [r for r in main if r["glove"] == glove]
    table = {g: rates(items) for g, items in groups.items()}
    table.update(
        ci=bootstrap(main),
        ciSlow=bootstrap(slow),
        ablation=internal(main, p),
        pairs=rebound(variants, lookup),
        stability=stability(variants, lookup, p),
        rejected=dict(
            Counter(r["reason"] for r in main if r["T"] and r["80"]["seconds"] is None)
        ),
        newFPs=[r["key"] for r in rr if r["80"]["fp"] and not r["79"]["fp"]],
    )
    table["pass"] = (
        passes(table["total"]) and passes(table["slow"]) and not table["newFPs"]
    )
    save("Resultados.json", table)
    with (HERE / "Comparacion.csv").open("w") as f:
        for i, r in enumerate(rr):
            row = {k: v for k, v in r.items() if k not in (*LABELS, "old", "idx")}
            for l in LABELS:
                row.update({l + "_" + k: v for k, v in r[l].items()})
            if i == 0:
                writer = csv.DictWriter(f, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
    np.savez(HOME / "auditoria.npz", p=p, z=z)
    print(table["total"], table["slow"], table["pairs"], table["newFPs"])


if __name__ == "__main__":
    torch.set_num_threads(4)
    if "--sellar" in sys.argv:
        assert not (HERE / "Sello.json").exists()
        save("Sello.json", stamp())
    else:
        evaluate()
