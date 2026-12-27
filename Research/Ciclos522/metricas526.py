"""Conservación por archivo, alarmas separadas y cobertura por mano."""

from collections import Counter
import json
from metricas502 import groups as baseline, overview, deltas, target as target
from metricas490 import intervals, mark, auc
from rutas526 import HERE


def groups(rows):
    g = baseline(rows)
    for key, lo, hi in [("rapido", 0, 7), ("inferior", 7, 8), ("lento", 8, 11)]:
        g[key] = [r for r in rows if r["T"] and lo <= r["T"] < hi]
    for fam in ("weibull", "doble"):
        seeds = {r["seed"] for r in rows if r["T"] and r["family"] == fam}
        if seeds:
            g["familia_" + fam] = [r for r in rows if r["seed"] in seeds]
    return g


def type_error(r, name):
    p = r[name]
    if not p:
        return None
    if not r["T"]:
        return "control"
    if p["at"] + 1e-7 < r["start"] + r["T"]:
        return "anticipado"
    if p["side"] == 1 and r["T"] < 8:
        return "alarma"
    if p["side"] == -1 and r["T"] >= 8:
        return "corta"
    if not mark(r, p)["useful"]:
        return "fuera"
    return None


def measures(sub, k):
    result = overview(sub, k)
    c = Counter()
    new = []
    for r in sub:
        old = r["496"]
        out = r[k]
        wrong = type_error(r, k)
        if old and not out:
            c["removed"] += 1
        if mark(r, old)["useful"] and not mark(r, out)["useful"]:
            c["lostCorrect"] += 1
        if old and out != old:
            c["modified"] += 1
        if wrong:
            c[wrong] += 1
            if type_error(r, "496") != wrong:
                c["new_" + wrong] += 1
        if out and not old and mark(r, out)["point"]:
            new.append(abs(out["t"] - r["T"]))
    result.update(
        {
            name: c[name]
            for name in [
                "modified",
                "removed",
                "lostCorrect",
                "alarma",
                "new_alarma",
                "corta",
                "new_corta",
                "new_fuera",
                "anticipado",
                "new_control",
                "new_anticipado",
            ]
        }
    )
    result["newMAE"] = sum(new) / len(new) if new else None
    return result


def criteria(g):
    a, b = [g["total"][k] for k in ("496", "526")]
    return dict(
        retains=b["removed"] == b["lostCorrect"] == 0,
        newPoint=b["newMAE"] is None or b["newMAE"] < 0.5,
        controls=b["new_fp"] == b["new_control"] == b["new_anticipado"] == 0,
        falseLong=b["new_alarma"] == 0,
        short=b["new_corta"] == 0,
        coverage=b["anyPositive"] > a["anyPositive"],
        useful=b["useful"] > a["useful"],
        precision=b["useful"] * a["anyPositive"] >= a["useful"] * b["anyPositive"],
        slow=g["objetivo"]["526"]["useful"] >= g["objetivo"]["496"]["useful"],
    )


def curves(rows):
    result = {}
    for name, sub, key in [
        ("event", [r for r in rows if r["valid"]], "event"),
        ("late", [r for r in rows if r["valid"] and 7 <= (r["T"] or 0) <= 8.5], "late"),
    ]:
        y = [(bool(r["T"]) if key == "event" else r["T"] >= 8) for r in sub]
        result[name] = {
            m: auc(y, [r[m][key] for r in sub])
            for m in ["dual", "neural", "seq", "geo", "red"]
        }
        for i in range(4):
            result[name][str(i)] = auc(
                y, [r["red"]["arms"][i][0 if key == "event" else 2] for r in sub]
            )
        for j in range(4):
            result[name][f"p{j}"] = auc(y, [r["red"]["curve"][key][j] for r in sub])
    return result


def reproducibility(rows, k):
    """Una recuperación y sus tres codificaciones juntas por mano."""
    results = Counter()
    for seed in {r["seed"] for r in rows}:
        chunk = [r for r in rows if r["seed"] == seed]
        positive = [r for r in chunk if r["T"]]
        assert len(positive) == 3 and len({r["crf"] for r in positive}) == 3
        results["hands"] += 1
        count = sum(mark(r, r[k])["useful"] for r in positive)
        for m in (1, 2, 3):
            results[f"useful{m}"] += int(count >= m)
        for name in ("control", "anticipado", "alarma", "corta", "fuera"):
            results[name] += int(any(type_error(r, k) == name for r in chunk))
    return dict(results)


def report(rows, methods):
    g = groups(rows)
    table = {
        name: {
            k: measures(sub, k)
            for k in (
                methods
                if name
                in ["total", "objetivo", "control", "inferior", "rapido", "lento"]
                else ("496", "520", "520R", "526")
            )
        }
        for name, sub in g.items()
    }
    gates = criteria(table)
    out = dict(
        groups=table,
        hands={
            j: {k: reproducibility(g[j], k) for k in ("496", "520", "520R", "526")}
            for j in ("total", "objetivo", "inferior")
        },
        criteria=gates,
        passed=all(gates.values()),
        reference="526" if all(gates.values()) else "496",
        ranges={
            j: intervals(g[j], "526", "496")
            for j in ["total", "objetivo", "inferior", "control"]
        },
        relative={j: deltas(g[j], "526") for j in ["objetivo", "llegadas"]},
        scores=curves(rows),
        reasons=dict(Counter(r["reason526"] for r in g["objetivo"] if not r["526"])),
    )
    (HERE / "Resultados526.json").write_text(
        json.dumps(out, indent=2, allow_nan=False, ensure_ascii=False) + "\n"
    )
    print(gates)
    for j in ["total", "objetivo", "inferior", "rapido", "lento"]:
        for k in ["496", "520", "520R", "526"]:
            d = table[j][k]
            print(
                j,
                k,
                *[
                    d[key]
                    for key in "positive anyPositive useful fp alarma corta mae".split()
                ],
            )
    return out
