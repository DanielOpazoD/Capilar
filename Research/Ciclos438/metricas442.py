"""Usa mark, tally y compare de 388. Remuestrea las manos completas de 442."""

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


REFS = (
    "base",
    "principal",
    "revisada",
    "anterior",
    "previa",
    "v388",
    "ultima",
    "referencia",
    "prev406",
    "prev412",
    "prev418",
    "prev424",
    "prev430",
    "prev436",
    "prev436r",
)
READERS = REFS + (
    "tabular",
    "temporal",
    "hipotesis",
    "pares",
    "sinObservador",
    "sinAjuste",
    "final",
)
FALLOS = ("fp", "under", "over")


def read():
    with (HERE / "Evaluacion442.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({r["key"] for r in rows}) == 960
    by_hash = {}
    for row in rows:
        row["stats"] = {k: mark(row, k) for k in READERS}
        if row["sha"] in by_hash:
            other = by_hash[row["sha"]]
            for k in READERS:
                assert other[k + "_side"] == row[k + "_side"]
                for f in ("t", "at"):
                    assert (
                        abs(
                            float(other[k + "_" + f] or 0)
                            - float(row[k + "_" + f] or 0)
                        )
                        < 1e-4
                    )
        by_hash[row["sha"]] = row
    assert (
        len(by_hash)
        == 960
        - json.loads((HERE / "Pixeles442b.json").read_text())["summary"]["all"][
            "sameFile"
        ]
    )
    return rows


def bootstrap(rows, reference="anterior"):
    # Agrupar toda la mano. Remuestrear dentro de cada serie y lado del corte.
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["seed"]].append(r)
    assert len(grouped) == 48
    strata = defaultdict(list)
    for rr in grouped.values():
        assert len(rr) == 20
        goal = {float(r["T"]) for r in rr if r["T"]}
        assert len(goal) == 1
        late = int(rr[0]["band"])
        assert len({r["band"] for r in rr}) == 1 and 0 <= late <= 3
        vals = []
        for k in (reference, "final"):
            cells = [r["stats"][k] for r in rr]
            mask = [
                r["stats"]["final"].get("valid") and r["stats"][reference].get("valid")
                for r in rr
            ]
            vals.append(
                [
                    sum(c.get(u, 0) for c in cells)
                    for u in ("valid", "joint", "error", "fp", "useful")
                ]
                + [
                    sum(
                        c.get("error", 0) for m, c in zip(mask, cells, strict=True) if m
                    ),
                    sum(bool(m) for m in mask),
                ]
            )
        strata[rr[0]["tag"], late].append(vals)
    rng = np.random.default_rng(442)
    allrows = np.zeros((10000, 2, 7))
    target = np.zeros_like(allrows)
    for key, values in sorted(strata.items()):
        v = np.array(values)
        chunk = v[rng.integers(len(v), size=(10000, len(v)))].sum(1)
        allrows += chunk
        if key[1] in (1, 2):
            target += chunk

    def ci(x):
        a = x[:, 1] - x[:, 0]
        return {
            "n": int(np.isfinite(a).sum()),
            "bounds": np.percentile(a[np.isfinite(a)], [2.5, 97.5]).tolist()
            if np.any(np.isfinite(a))
            else [],
        }

    with np.errstate(invalid="ignore", divide="ignore"):
        return {
            "valid": ci(target[:, :, 0]),
            "joint": ci(target[:, :, 1]),
            "mae": ci(target[:, :, 2] / target[:, :, 0]),
            "common": ci(target[:, :, 5] / target[:, :, 6]),
            "fp": ci(allrows[:, :, 3]),
            "useful": ci(allrows[:, :, 4]),
        }


def summarize(rows):
    t = [r for r in rows if 6 <= float(r["T"] or 0) < 8]
    subsets = {
        "all": rows,
        "target": t,
        "fast": [r for r in rows if 0 < float(r["T"] or 0) < 6],
        "six": [r for r in t if float(r["T"]) < 7],
        "seven": [r for r in t if float(r["T"]) >= 7],
        "short": [r for r in rows if 0 < float(r["T"] or 0) < 8],
        "late": [r for r in rows if 8 <= float(r["T"] or 0) <= 8.5],
    }
    out = {s: {m: tally(v, m) for m in READERS} for s, v in subsets.items()}
    out["changes"] = {
        s: {k: compare(v, "final", k) for k in REFS} for s, v in subsets.items()
    }
    out["reasons"] = dict(Counter(r["decision"] for r in rows))
    out["hands"] = len({r["seed"] for r in rows})
    out["profiles"] = sum(int(r["valid"]) for r in rows)
    return out


def gate(report):
    risk = {
        group: {
            ref: {f: v["plus_" + f] for f in FALLOS}
            for ref, v in report[group]["changes"]["all"].items()
        }
        for group in ("examen", "replica")
    }
    a = report["both"]["target"]
    both = report["both"]["all"]
    refs = (
        "anterior",
        "prev412",
        "prev418",
        "prev424",
        "prev430",
        "prev436",
        "prev436r",
    )
    ok = {
        "safety": not any(any(v.values()) for s in risk.values() for v in s.values()),
        "prolonged": both["final"]["long"] >= max(1, *(both[k]["long"] for k in refs)),
    }
    for k in refs:
        p = report["both"]["changes"]["target"][k]["errors"]
        ok.update(
            {
                k + "_coverage": a["final"]["valid"] > a[k]["valid"],
                k + "_hits": a["final"]["joint"] > a[k]["joint"],
                k + "_mae": bool(
                    a[k]["valid"]
                    and a["final"]["valid"]
                    and a["final"]["mae"] < a[k]["mae"]
                ),
                k + "_common": bool(p and p[1] <= p[0]),
                k + "_useful": both["final"]["useful"] > both[k]["useful"],
            }
        )
    return {"criteria": ok, "promote": all(ok.values()), "risk": risk}


def main():
    rows = read()
    result = {
        tag: summarize([r for r in rows if tag == "both" or r["tag"] == tag])
        for tag in ("both", "examen", "replica")
    }
    result["bootstrap"] = bootstrap(rows)
    result["vs400"] = bootstrap(rows, "referencia")
    result["vs406"] = bootstrap(rows, "prev406")
    result["vs412"] = bootstrap(rows, "prev412")
    result["vs418"] = bootstrap(rows, "prev418")
    result["vs424"] = bootstrap(rows, "prev424")
    result["vs430"] = bootstrap(rows, "prev430")
    result["vs436"] = bootstrap(rows, "prev436")
    result["vs436r"] = bootstrap(rows, "prev436r")
    result["gate"] = gate(result)
    result["strata"] = {
        s: {
            k: summarize([r for r in rows if r[s] == k])
            for k in sorted({r[s] for r in rows})
        }
        for s in ("family", "light", "motion", "crf", "contrast", "glove")
    }
    (HERE / "Resultados442.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    with (HERE / "Alertas442.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["key", "seed", "case", "T", "alert", "method", "new_vs"])
        for r in rows:
            for k in REFS + ("final",):
                for flag in FALLOS:
                    if r["stats"][k].get(flag):
                        w.writerow(
                            [
                                r["key"],
                                r["seed"],
                                r["case"],
                                r["T"],
                                flag,
                                k,
                                ",".join(
                                    j for j in REFS if not r["stats"][j].get(flag)
                                ),
                            ]
                        )
    return result


if __name__ == "__main__":
    print(main()["gate"])
