"""Puntuación independiente del aprendizaje. Solo se necesita NumPy."""

import csv
import functools
import itertools
import json
import operator
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MODES = (
    "base",
    "mezcla",
    "revision",
    "tiempo",
    "freno",
    "sinFreno",
    "sinCalidad",
    "sinCategoria",
    "estricta",
    "amplia",
    "principal",
)
BANKS = {"Examen": 480, "Replica": 480, "Factor": 384, "Estres": 300, "Previo": 2260}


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


def read(name):
    with (HERE / (name + "364.csv")).open() as f:
        rr = list(csv.DictReader(f))
    assert len(rr) == BANKS[name]
    for r in rr:
        r["stats"] = {k: mark(r, k) for k in MODES}
    return rr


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


def report(rows):
    return {m: tally(rows, m) for m in MODES}


def bootstrap(rows, slow):
    hands = defaultdict(list)
    for r in rows:
        hands[r["seed"]].append(r)
    strata = defaultdict(list)
    for group in hands.values():
        assert len(group) == 16
        subset = [r for r in group if not slow or float(r["T"] or 0) >= 6]
        strata[group[0]["bank"], group[0]["band"]].append(
            [
                [
                    sum(r["stats"][m].get(f, 0) for r in subset)
                    for f in ("joint", "valid", "error", "fp", "useful", "long")
                ]
                for m in ("base", "mezcla", "revision", "principal")
            ]
        )
    rng = np.random.default_rng(364)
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
        for i, mode in enumerate(("base", "mezcla", "revision"))
    }


def ranges(rows):
    x = (0, 3, 6, 7.5, 8, 10)
    return [
        report([r for r in rows if r["T"] and start <= float(r["T"]) < end])
        for start, end in itertools.pairwise(x)
    ]


def experiment(rows):
    score = report(rows)
    slow = [r for r in rows if float(r["T"] or 0) >= 6]
    return {
        "all": score,
        "slow": report(slow),
        "target": report([r for r in slow if float(r["T"]) < 8]),
        "late": report([r for r in slow if float(r["T"]) >= 8]),
        "bands": ranges(rows),
        "reasons": dict(Counter(r["reason"] for r in slow if not r["principal_side"])),
        "stops": report(
            [r for r in rows if r["case"] == "detenida" and r["light"] == "descenso"]
        ),
        "veryLate": sum(float(r["T"] or 0) > 9.25 for r in rows),
    }


def gate(groups, mode):
    out = {}
    for name in ("Examen", "Replica", "Factor", "Estres", "Previo"):
        s = groups[name]["all"][mode]
        out["safety_" + name] = s["new_fp"] + s["new_over"] + s["new_under"] == 0
    v = groups["Nuevo"]["slow"]
    ref = v["base"]
    u = v[mode]
    new = groups["Nuevo"]["all"]
    out.update(
        hits=u["joint"] > ref["joint"],
        coverage=u["valid"] > ref["valid"],
        error=bool(u["valid"] and ref["valid"] and u["mae"] < ref["mae"]),
        total=new[mode]["joint"] >= new["mezcla"]["joint"],
    )
    out["pass"] = all(out.values())
    return out


def security(bank):
    alert = []
    for name in BANKS:
        for r in bank[name]:
            flags = {
                k: next(
                    (
                        v
                        for v in ("controlFP", "early", "over", "under")
                        if r["stats"][k].get(v)
                    ),
                    "",
                )
                for k in MODES
            }
            if any(flags.values()):
                alert.append(
                    dict(
                        group=name,
                        **{
                            k: r[k]
                            for k in (
                                "bank",
                                "key",
                                "seed",
                                "light",
                                "T",
                                "limit",
                                "case",
                                "reason",
                            )
                        },
                        **flags,
                    )
                )
    with (HERE / "Alarmas364.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(alert[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(alert)


def factors(rr):
    axes = ("family", "motion", "light", "crf")
    result = {}
    for key, levels in zip(
        axes,
        [("hill", "doble"), ("0", "1"), ("estable", "descenso"), ("18", "28")],
        strict=True,
    ):
        pairs = defaultdict(dict)
        for r in rr:
            pairs[tuple(r[k] for k in ("seed", "case", *axes) if k != key)][r[key]] = r
        assert len(pairs) == 192 and all(set(p) == set(levels) for p in pairs.values())
        calc = []
        for p in pairs.values():
            a, b = (p[x] for x in levels)
            assert a["T"] == b["T"]
            if a["T"] and a["m_valid"] == "1.0" and b["m_valid"] == "1.0":
                t = float(a["T"])
                m, n = float(a["m_clock"]), float(b["m_clock"])
                calc.append([abs(n - m), abs(m - t), abs(n - t)])
        result[key] = {
            "n": len(calc),
            "stats": np.mean(calc, 0).tolist(),
            "groups": {k: report([r for r in rr if r[key] == k]) for k in levels},
        }
    return result


def quality(rr):
    obs = [r for r in rr if r["codec"]]

    def count(high):
        rows = [r for r in obs if (int(r["crf"]) >= 25) == high]
        return [sum(float(r["codec"]) >= 0.65 for r in rows), len(rows)]

    return {
        "high": count(True),
        "low": count(False),
        "missing": len(rr) - len(obs),
        "blocked": sum(r["loss"] == "True" for r in obs),
    }


def stages(rows):
    """Describir el orden de comprobación de los casos sin tiempo previo."""

    def conditions(r):
        def val(k):
            return float(r["m_" + k])

        return [
            not r["base_side"],
            r["m_eligible"] == "True",
            bool(r["codec"]) and r["loss"] == "False",
            min(val("t"), val("clock")) >= 8,
            float(r["long"]) > 0.6,
            float(r["finish"]) > 1,
            val("rank") >= 0.90
            and val("coherence") >= 0.65
            and val("worstDrop") > 0.025,
            val("crossMargin") >= 0,
        ]

    out = {}
    for k in ("prolongado", "previo", "control"):
        subset = [
            r
            for r in rows
            if (
                "control"
                if not r["T"]
                else "prolongado"
                if float(r["T"]) >= 8
                else "previo"
            )
            == k
        ]
        checks = np.array([conditions(r) for r in subset], dtype=int).reshape(-1, 8)
        counts = checks.cumprod(1).sum(0).tolist()
        assert counts[-1] == sum(
            r["principal_side"] == "1" and not r["principal_t"] for r in subset
        )
        out[k] = [len(subset), *counts]
    return out


def ordering(rows, bank):
    curves = json.loads((HERE / (bank + "Curvas364.json")).read_text())
    groups = defaultdict(dict)
    for r in rows:
        groups[tuple(r[k] for k in ("seed", "family", "motion", "light", "crf"))][
            r["case"]
        ] = r
    ordered = []
    gaps = []
    both = bad = accurate = accurate_both = 0
    for group in groups.values():
        a, b = group["llega"], group["detenida"]
        assert a["T"] and not b["T"]
        positive = a["stats"]["principal"]
        alarm = b["stats"]["principal"].get("fp", 0)
        bad += alarm
        both += int(bool(positive) and alarm)
        accurate += positive.get("joint", 0)
        accurate_both += positive.get("joint", 0) * alarm
        if a["m_valid"] == b["m_valid"] == "1.0":
            # Exploratorio. Diferencia con signo, detención menos recuperación.
            gaps.append(
                [
                    np.mean(curves[b["key"]][k][-3:])
                    - np.mean(curves[a["key"]][k][-3:])
                    for k in ("target", "estimated")
                ]
            )
            ordered.append(
                [float(a[k]) - float(b[k]) for k in ("finish", "m_signal", "m_speed")]
            )
    x = np.asarray(ordered)
    return {
        "total": len(groups),
        "n": len(ordered),
        "correct": (x > 0).sum(0).tolist(),
        "ties": (x == 0).sum(0).tolist(),
        "exploratory": {
            "medianGap": np.median(gaps, axis=0).tolist(),
            "alarms": bad,
            "both": both,
            "joint": accurate,
            "jointWithAlarm": accurate_both,
        },
    }


def main():
    bank = {name: read(name) for name in BANKS}
    allrows = functools.reduce(operator.iadd, bank.values(), [])
    assert len({r["key"] for r in allrows}) == len(allrows)
    identities = {}
    for k, rows in bank.items():
        for r in rows:
            assert identities.setdefault(r["seed"], k) == k
    security(bank)
    rr = bank["Nuevo"] = bank["Examen"] + bank["Replica"]
    assert len({r["seed"] for r in rr}) == 60
    for key in ("estable", "inversa", "descenso", "rebote"):
        bank[key] = [r for r in rr if r["light"] == key]
    groups = {k: experiment(rows) for k, rows in bank.items()}
    result = {
        "groups": groups,
        "bootstrap": {"all": bootstrap(rr, False), "slow": bootstrap(rr, True)},
        "gate": {k: gate(groups, k) for k in MODES[3:]},
        "quality": {k: quality(bank[k]) for k in ("Nuevo", "Factor", "Estres")},
        "factor": factors(bank["Factor"]),
        "stages": {k: stages(bank[k]) for k in ("Nuevo", "Factor", "Estres", "Previo")},
        "ordering": {k: ordering(bank[k], k) for k in ("Factor", "Estres")},
    }
    (HERE / "Resultados364.json").write_text(
        json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    return result


if __name__ == "__main__":
    print(main()["gate"]["principal"])
