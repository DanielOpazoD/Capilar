"""Funciones mark, tally, bootstrap y compare de Ciclos366/metricas370.py."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def mark(r, k):
    side, t, at = [r[k + "_" + f] for f in ("side", "t", "at")]
    if not side:
        assert not t and not at
        return {}
    assert (t and 0 <= float(t) <= 10) or (not t and side == "1")
    assert side in ("-1", "1", "0") and at
    if not r["T"]:
        return {"fp": 1, "controlFP": 1}
    truth = float(r["T"])
    if float(at) + 1e-7 < float(r["start"]) + truth:
        return {"fp": 1, "early": 1}
    same = int(side) == (1 if truth >= 8 else -1)
    out = {
        "answer": 1,
        "long": int(same and truth >= 8),
        "over": int(side == "1" and truth < 8),
        "under": int(side == "-1" and truth >= 8),
        "ambig": int(side == "0"),
        "only": int(not t),
    }
    if t:
        e = float(t) - truth
        out.update(
            valid=1,
            error=abs(e),
            bias=e,
            large=int(abs(e) >= 1),
            hit=int(abs(e) < 0.5),
            joint=int(same and abs(e) < 0.5),
        )
    out["useful"] = int(same and (truth >= 8 or out.get("hit", 0)))
    return out


def tally(rows, k):
    a = Counter()
    pair = []
    sn = set()
    gains = set()
    for r in rows:
        s = r["stats"][k]
        b = r["stats"]["base"]
        a.update(s)
        for j in ("fp", "over", "under", "joint", "valid", "useful"):
            d = s.get(j, 0) - b.get(j, 0)
            if d:
                a[("new_" if d > 0 else "lost_") + j] += 1
        if s.get("valid") and b.get("valid"):
            pair.append((b["error"], s["error"]))
        if s.get("joint"):
            sn.add(r["seed"])
        if s.get("valid") and not b.get("valid"):
            gains.add(r["seed"])
            a["openHits"] += s.get("joint", 0)
    data = {
        j: a[j]
        for j in (
            "answer",
            "valid",
            "joint",
            "hit",
            "large",
            "long",
            "over",
            "under",
            "ambig",
            "only",
            "useful",
            "fp",
            "controlFP",
            "early",
            "openHits",
        )
    }
    for j in ("fp", "over", "under", "joint", "valid", "useful"):
        for p in ("new_", "lost_"):
            data[p + j] = a[p + j]
    n = sum(bool(r["T"]) for r in rows)
    data.update(
        n=n,
        controls=len(rows) - n,
        prolonged=sum(float(r["T"] or 0) >= 8 for r in rows),
        mae=a["error"] / a["valid"] if a["valid"] else None,
        bias=a["bias"] / a["valid"] if a["valid"] else None,
        common=len(pair),
        paired=np.mean(pair, 0).tolist() if pair else [],
        hitHands=len(sn),
        newHands=len(gains),
    )
    return data


def bootstrap(rows, slow, modes=("base", "principal", "estricta", "candidato")):
    assert len(modes) >= 2
    hands = defaultdict(list)
    for r in rows:
        hands[r["seed"]].append(r)
    strata = defaultdict(list)
    for group in hands.values():
        assert len(group) == 16
        subset = [r for r in group if not slow or float(r["T"] or 0) >= 6]
        strata[group[0]["tag"], group[0]["band"]].append(
            [
                [
                    sum(r["stats"][m].get(f, 0) for r in subset)
                    for f in ("joint", "valid", "error", "fp", "useful", "long")
                ]
                for m in modes
            ]
        )
    rng = np.random.default_rng(370)
    samples = np.zeros((10000, len(modes), 6))
    for g in sorted(strata):
        x = np.array(strata[g])
        samples += x[rng.integers(len(x), size=(10000, len(x)))].sum(1)
    samples[:, :, 2] = np.divide(
        samples[:, :, 2],
        samples[:, :, 1],
        out=np.full((10000, len(modes)), np.nan),
        where=samples[:, :, 1] > 0,
    )
    return {
        mode: {
            f: np.nanpercentile(
                samples[:, -1, j] - samples[:, i, j], [2.5, 97.5]
            ).tolist()
            for j, f in enumerate(("joint", "valid", "mae", "fp", "useful", "long"))
        }
        for i, mode in enumerate(modes[:-1])
    }


def compare(rr, key, ref):
    common = []
    result = Counter()
    for r in rr:
        a, b = r["stats"][key], r["stats"][ref]
        for field in ("joint", "valid", "fp", "under", "over", "long", "useful"):
            d = a.get(field, 0) - b.get(field, 0)
            if d:
                result[("plus_" if d > 0 else "minus_") + field] += 1
        if a.get("valid") and b.get("valid"):
            common.append([b["error"], a["error"]])
    return dict(
        n=len(common),
        errors=np.mean(common, axis=0).tolist() if common else [],
        **{
            prefix + field: result[prefix + field]
            for prefix in ("plus_", "minus_")
            for field in ("joint", "valid", "fp", "under", "over", "long", "useful")
        },
    )


READERS = (
    "base",
    "principal",
    "revisada",
    "anterior",
    "previa",
    "normal",
    "doble",
    "pares",
    "ambos",
    "final",
)
REFS = READERS[:5]


def split(rows):
    return {
        "all": rows,
        "fast": [r for r in rows if 0 < float(r["T"] or 0) < 6],
        "slow": [r for r in rows if float(r["T"] or 0) >= 6],
        "target": [r for r in rows if 6 <= float(r["T"] or 0) < 8],
        "late": [r for r in rows if float(r["T"] or 0) >= 8],
    }


def summarize(rows):
    sub = split(rows)
    out = {s: {m: tally(v, m) for m in READERS} for s, v in sub.items()}
    out["safety"] = {k: compare(rows, "final", k) for k in REFS}
    out["common"] = {k: compare(sub["slow"], "final", k) for k in REFS}
    for s in ("slow", "target", "late", "all"):
        for k in READERS:
            v = out[s][k]
            v["MAEwithin"] = sum(
                r["stats"][k].get("valid", 0) and r["stats"][k]["error"] < 0.5
                for r in sub[s]
            )
    return out


def load(name):
    with (HERE / name).open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["stats"] = {k: mark(r, k) for k in READERS}
    return rows


def audit(rows):
    counts = Counter(r["tag"] for r in rows)
    assert counts == {"examen": 320, "replica": 320, "estres": 200}
    assert (
        len({r["key"] for r in rows}) == 840 and len({r["seed"] for r in rows}) == 140
    )
    parts = {k: [r for r in rows if r["tag"] == k] for k in counts}
    parts["principal"] = parts["examen"] + parts["replica"]
    tables = {k: summarize(u) for k, u in parts.items()}
    slow = tables["principal"]["slow"]
    gate = {k: slow["final"][k] > slow["anterior"][k] for k in ("valid", "joint")}
    gate["mae"] = (
        slow["final"]["mae"] is not None
        and slow["final"]["mae"] < slow["anterior"]["mae"]
    )
    for tag in counts:
        gate[tag] = all(
            v[k] == 0
            for v in tables[tag]["safety"].values()
            for k in ("plus_fp", "plus_under", "plus_over")
        )
    return {
        "tables": tables,
        "gate": dict(gate, passed=all(gate.values())),
        "bootstrap": bootstrap(parts["principal"], True, (*REFS, "final")),
        "unique": len({r["sha"] for r in rows}),
    }


def main():
    rows = load("Evaluacion388.csv")
    results = audit(rows)
    (HERE / "Resultados388.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
    with (HERE / "Alertas388.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        keys = ("key", "seed", "tag", "light", "case", "T", "decision")
        w.writerow((*keys, *READERS))
        for r in rows:
            flags = [
                next(
                    (
                        f
                        for f in ("controlFP", "early", "under", "over")
                        if r["stats"][m].get(f)
                    ),
                    "",
                )
                for m in READERS
            ]
            if any(flags):
                w.writerow([r[k] for k in keys] + flags)
    return results


if __name__ == "__main__":
    print(main()["gate"])
