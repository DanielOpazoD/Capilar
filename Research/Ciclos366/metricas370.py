"""Cómputo portátil de Capilar 370. Criterios puntuales heredados de 364."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from politica369 import MODES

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
    assert len(modes) == 4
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
    samples = np.zeros((10000, 4, 6))
    for g in sorted(strata):
        x = np.array(strata[g])
        samples += x[rng.integers(len(x), size=(10000, len(x)))].sum(1)
    samples[:, :, 2] = np.divide(
        samples[:, :, 2],
        samples[:, :, 1],
        out=np.full((10000, 4), np.nan),
        where=samples[:, :, 1] > 0,
    )
    return {
        mode: {
            f: np.nanpercentile(
                samples[:, 3, j] - samples[:, i, j], [2.5, 97.5]
            ).tolist()
            for j, f in enumerate(("joint", "valid", "mae", "fp", "useful", "long"))
        }
        for i, mode in enumerate(modes[:-1])
    }


MAIN = ("examen", "replica")
STAGES = (
    "truth",
    "rgb",
    "mp4",
    "time",
    "tracking",
    "rest",
    "zone",
    "light",
    "median",
    "scaled",
    "network",
)
METHODS = ("target", "old", "masked", "shuffled", "simple", "pares", "fusion")


def read():
    with (HERE / "Evaluacion370.csv").open() as f:
        rr = list(csv.DictReader(f))
    for r in rr:
        r["stats"] = {m: mark(r, m) for m in MODES}
    return rr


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


def report(rows):
    slow = [r for r in rows if float(r["T"] or 0) >= 6]

    def summarize(rs):
        return {m: tally(rs, m) for m in MODES}

    return {
        "all": summarize(rows),
        "slow": summarize(slow),
        "target": summarize([r for r in slow if float(r["T"]) < 8]),
        "late": summarize([r for r in slow if float(r["T"]) >= 8]),
        "common": {
            ref: compare(slow, "candidato", ref)
            for ref in ("base", "principal", "estricta")
        },
        "changes": {
            ref: compare(rows, "candidato", ref)
            for ref in ("base", "principal", "estricta")
        },
        "reasons": dict(Counter(r["reason"] for r in slow if not r["candidato_side"])),
        "controls": dict(
            Counter(
                r["case"] + "." + r["light"]
                for r in rows
                if r["stats"]["candidato"].get("controlFP")
            )
        ),
    }


def optical(rows):
    def values(k):
        return np.array(
            [
                float(r[k])
                / (1 if k in ("truth", "network", "scaled") else float(r["amp"]))
                for r in rows
            ]
        )

    return {
        k: {
            "median": float(np.median(x)),
            "ordered": int((x > 0).sum()),
            "n": len(x),
            "mae": float(abs(x - values("truth")).mean()),
        }
        for k in STAGES
        if len(x := values(k))
    }


def auc(pos, neg):
    # La detención tiene mayor déficit. Cada película se puede contrastar con cualquier otra.
    differences = neg[:, None] - pos[None, :]
    return float(
        (np.sum(differences > 0) + 0.5 * np.sum(differences == 0)) / differences.size
    )


def contrast(rows):
    ids = {r["key"]: r for r in rows}
    pairs = [
        (r, ids[r["sibling"]]) for r in rows if r["sibling"] and float(r["T"]) >= 6
    ]
    assert all(
        r["seed"] == s["seed"]
        and r["light"] == s["light"]
        and r["case"] == "llega"
        and s["case"] == "detenida"
        for r, s in pairs
    )
    seen = [(r, s) for r, s in pairs if r["tracking"] == s["tracking"] == "1.0"]
    assert seen

    def x(k):
        return np.array([[float(p["final_" + k]) for p in v] for v in seen])

    truth = x("target")
    out = {}
    for k in METHODS:
        u = x(k)
        e = u - truth
        dif = u[:, 1] - u[:, 0]
        # ROC descriptiva. Este umbral no se emplea para decidir lecturas.
        negatives = np.sort(u[:, 1])
        budget = int(np.floor(len(negatives) * 0.0125))
        bound = negatives[budget]
        out[k] = {
            "gap": float(np.median(dif)),
            "mae": float(abs(e).mean()),
            "common": float(abs(e.mean(1)).mean()),
            "delta": float(abs(e[:, 1] - e[:, 0]).mean()),
            "ordered": int((dif > 0).sum()),
            "auc": auc(*u.T),
            "success": int(((u[:, 0] <= 0.1) & (u[:, 1] > 0.1)).sum()),
            "false": int((u[:, 1] <= 0.1).sum()),
            "lowFP": int((u[:, 0] < bound).sum()),
            "fpAtLimit": int((u[:, 1] < bound).sum()),
        }
    return {
        "total": len(pairs),
        "n": len(seen),
        "hands": len({r["seed"] for r, s in seen}),
        "methods": out,
    }


def gate(groups):
    g = groups["principal"]
    a, b = g["slow"]["candidato"], g["slow"]["base"]
    rules = {
        "more": a["valid"] > b["valid"],
        "hits": a["joint"] > b["joint"],
        "mae": a["mae"] < b["mae"],
        "global_hits": g["all"]["candidato"]["joint"] >= g["all"]["mezcla"]["joint"],
    }
    for key, group in groups.items():
        rules["safe_" + key] = all(
            group["changes"][ref][m] == 0
            for ref in ("base", "principal")
            for m in ("plus_fp", "plus_under", "plus_over")
        )
    return dict(rules, passed=all(rules.values()))


def main():
    rr = read()
    assert len(rr) == len({r["key"] for r in rr}) == 4744
    banks = {
        k: [r for r in rr if r["group"] == k]
        for k in (*MAIN, "estres", "ajuste", "seleccion", "historico")
    }
    assert list(map(len, banks.values())) == [320, 320, 200, 2164, 1080, 660]
    banks["principal"] = banks["examen"] + banks["replica"]
    new = banks["principal"] + banks["estres"]
    old = banks["ajuste"] + banks["seleccion"] + banks["historico"]
    for k in ("seed", "sha"):
        assert not {r[k] for r in new} & {r[k] for r in old}
    assert len({r["seed"] for r in new}) == 140
    hashes = defaultdict(list)
    for r in new:
        hashes[r["sha"]].append(r["key"])
    groups = {k: report(v) for k, v in banks.items()}
    with (HERE / "Etapas367.csv").open() as f:
        stages = list(csv.DictReader(f))
    assert len(stages) == 342
    physics = {
        k: optical([r for r in stages if r["bank"] == k]) for k in ("Factor", "Estres")
    }
    for crf in ("18", "28"):
        physics[crf] = optical(
            [r for r in stages if r["bank"] == "Factor" and r["crf"] == crf]
        )
    # Comparaciones auxiliares, sin usar la película gemela en inferencia.
    physical = {}
    for k in ("principal", "estres"):
        subset = [
            r
            for r in banks[k]
            if r["tracking"] == "1.0"
            and (r["case"] == "detenida" or float(r["T"] or 0) >= 6)
        ]
        physical[k] = {
            label: [
                sum(float(r["worst"]) > 0 for r in subset if r["case"] == label),
                sum(r["case"] == label for r in subset),
            ]
            for label in ("llega", "detenida")
        }
    res = {
        "groups": groups,
        "gate": gate(groups),
        "unique": len(hashes),
        "duplicates": [v for v in hashes.values() if len(v) > 1],
        "optical": physics,
        "fit": physical,
        "contrast": {
            k: contrast(banks[k]) for k in ("principal", "examen", "replica", "estres")
        },
        "bootstrap": {
            k: bootstrap(banks["principal"], k == "slow") for k in ("slow", "all")
        },
    }
    flags = []
    for r in rr:
        d = {
            m: next(
                (
                    name
                    for name in ("controlFP", "early", "over", "under")
                    if r["stats"][m].get(name)
                ),
                "",
            )
            for m in MODES
        }
        if any(d.values()):
            flags.append(
                dict(
                    {
                        k: r[k]
                        for k in (
                            "group",
                            "key",
                            "seed",
                            "T",
                            "case",
                            "limit",
                            "light",
                            "reason",
                        )
                    },
                    **d,
                )
            )
    with (HERE / "Alarmas370.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(flags[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(flags)
    (HERE / "Resultados370.json").write_text(
        json.dumps(res, allow_nan=False, ensure_ascii=False, indent=2) + "\n"
    )
    return res


if __name__ == "__main__":
    print(main()["gate"])
