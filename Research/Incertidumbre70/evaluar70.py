"""Evaluación pareada por identidad, incluyendo las abstenciones y los errores heredados."""

import csv
from collections import Counter, defaultdict

import numpy as np
from capas66 import save
from confirmar69 import proposal
from decision69 import checked as rule69
from evaluar61 import score, stats

from banco70 import HERE, TEST
from bandas70 import AXES, audit, components, intervals, supervised
from lotes70 import PAST, table
from politica70 import checked, decide, expanded, profile


def batch(name, config):
    old = rule69()
    source = supervised(name) if name in TEST else ((r, b, p, None) for r, b, p in table(name))
    for r, prior, p, target in source:
        v, s = p["reference"], p["signal"]
        base = prior or proposal(v, old)[0]
        trial, reason = decide(v, s, config)
        new = base or trial
        if base:
            assert new is base
        comp = components(s) if s else None
        bands = intervals(comp, config["calibration"]) if comp else {}
        a = profile(v, s) if s else None
        tier = expanded(a, s) if a and a["tier"] else None
        conditional = intervals(tier, config["tier"]) if tier else {}
        screen = None
        if s and np.mean(s["z"]) > 0:
            screen = dict(t90=comp["t"][0], at=v["start"] + 9.90)
        row = dict(
            name=name,
            r=r,
            orig=score(r, prior),
            base=score(r, base),
            new=score(r, new),
            candidate=score(r, trial),
            raw=score(r, screen),
            extra=bool(not base and trial),
            why=reason,
            state=p["state"],
            comp=comp,
            tier=tier,
            conditional=conditional,
            bands=bands,
            truth=target,
            detected=v and v["start"],
        )
        if trial:
            assert 0 < trial["t90"] < 9.90 and abs(trial["at"] - trial["onset"] - 9.90) < 1e-6
        yield row


def metrics(data):
    def result(key, pairs):
        return stats([(v["r"], v[key]) for v in pairs])

    report = {k: result(k, data) for k in ("orig", "base", "new", "candidate", "raw")}
    added = [v for v in data if v["extra"]]
    report["added"] = result("new", added)
    report["newFP"] = sum(int(v["new"]["fp"] and not v["base"]["fp"]) for v in data)
    report["competing"] = sum(
        int(v["candidate"]["seconds"] is not None and not v["extra"]) for v in data
    )
    report["newlyWrong"] = sum(
        int(v["extra"] and v["new"]["valid"] and not v["new"]["hit"]) for v in data
    )
    report["missing"] = sum(int(not v["comp"]) for v in data)
    report["hands"] = len({v["r"]["seed"] for v in data})
    assert report["new"]["valid"] == report["base"]["valid"] + report["added"]["valid"]
    assert report["new"]["hit"] == report["base"]["hit"] + report["added"]["hit"]
    assert report["newFP"] == report["new"]["fp"] - report["base"]["fp"]
    return report


def paired(data):
    # Intervalo percentil por mano completa. Mantener los dos pares de cada mano juntos.
    groups = defaultdict(lambda: np.zeros(7))
    for row in data:
        r, a, b = row["r"], row["base"], row["new"]
        groups[r["seed"]] += np.array(
            [
                r["T"] is not None,
                int(b["valid"]) - int(a["valid"]),
                int(b["hit"]) - int(a["hit"]),
                a["valid"],
                a["error"] or 0.0,
                b["valid"],
                b["error"] or 0.0,
            ]
        )
    a = np.array(list(groups.values()))
    rng = np.random.default_rng(7018)
    n = len(a)
    tr = a[rng.integers(0, n, (5000, n))].sum(1)
    low, high = np.quantile(tr[:, 1:3] / tr[:, :1], [0.025, 0.975], axis=0)
    use = tr[(tr[:, 3] > 0) & (tr[:, 5] > 0)]
    err = use[:, 6] / use[:, 5] - use[:, 4] / use[:, 3]
    return dict(
        coverage=[float(low[0]), float(high[0])],
        yield_hits=[float(low[1]), float(high[1])],
        mae=np.quantile(err, [0.025, 0.975]).tolist() if len(err) else None,
        riskUpperIfZero=1 - 0.05 ** (1 / n),
    )


def compare(data, adj):
    groups = {
        "todos": data,
        "cruce": [v for v in data if v["r"]["T"] is not None],
        "controles": [v for v in data if v["r"]["T"] is None],
        "detenido": [v for v in data if v["r"]["case"] in ("gemelo", "borde", "suave")],
        "nulo": [v for v in data if v["r"]["case"] == "nulo"],
        "activo": [v for v in data if v["r"]["case"] == "activo"],
        "rescatados": [v for v in data if v["extra"]],
    }
    for attr in ("glove", "auto", "amplitude", "fingers", "law", "condition"):
        for x in sorted(set(v["r"][attr] for v in data)):
            groups[f"{attr}={x}"] = [v for v in data if v["r"][attr] == x]
    return {
        key: {k: audit([(v["r"], v["comp"], v["truth"]) for v in rows], k, adj) for k in AXES}
        for key, rows in groups.items()
    }


def export(data):
    with (HERE / "Decisiones.csv").open("w", newline="") as h:
        w = csv.writer(h)
        w.writerow(
            [
                "grupo",
                "mano",
                "id",
                "tipo",
                "t90_real",
                "t90_67",
                "t90_69B",
                "t90_70",
                "fp_previo",
                "fp_actual",
                "agrega",
                "error_s",
                "seguimiento",
                "veredicto_70",
                "retirada_real",
                "retirada_estimada",
                "d_cota_grupo",
                "g_cota_grupo",
                "t_cota_grupo",
                *[
                    k + "_" + v
                    for k in AXES
                    for v in ("objetivo", "inferior", "centro", "superior", "unilateral")
                ],
            ]
        )
        for a in data:
            r = a["r"]
            line = [
                a["name"],
                r["seed"],
                r["key"],
                r["case"],
                r["T"],
                *[a[k]["seconds"] for k in ("orig", "base", "new")],
                int(a["base"]["fp"]),
                int(a["new"]["fp"]),
                int(a["extra"]),
                a["new"]["error"],
                a["state"],
                a["why"],
                r["start"],
                a["detected"],
                *[a["conditional"].get(k, {}).get("upper") for k in AXES],
            ]
            for k in AXES:
                z = a["bands"].get(k, {})
                line.extend(
                    [(a["truth"] or {}).get(k), *[z.get(b) for b in ("lo", "center", "hi", "upper")]]
                )
            w.writerow([round(q, 6) if isinstance(q, float) else q for q in line])


def run():
    config = checked()
    groups = {}
    calibration = {}
    for name in (*TEST, *PAST):
        data = list(batch(name, config))
        groups[name] = data
        if name in TEST:
            calibration[name] = compare(data, config["calibration"])
        print(name, metrics(data)["added"], flush=True)
    fresh = groups["examen"] + groups["replica"]
    hist = sum([groups[k] for k in PAST], [])
    export(fresh + groups["borde"] + groups["escalera"] + hist)
    calibration["total"] = compare(fresh, config["calibration"])
    for key, subset in [(k, groups[k]) for k in TEST] + [("total", fresh)]:
        for label, records in [
            ("estrato", subset),
            ("estrato_control", [v for v in subset if v["r"]["T"] is None]),
            ("estrato_rescate", [v for v in subset if v["extra"]]),
        ]:
            calibration[key][label] = {
                k: audit([(v["r"], v["tier"], v["truth"]) for v in records], k, config["tier"])
                for k in AXES
            }
    allrows = {**groups, "total": fresh, "previos": hist}
    for attr in ("glove", "auto", "amplitude", "fingers", "law", "condition", "pressure"):
        for x in sorted(set(v["r"][attr] for v in fresh)):
            allrows[f"{attr}={x}"] = [v for v in fresh if v["r"][attr] == x]
    for a, b in [(6.0, 7.5), (7.5, 9.5), (9.0, 9.5)]:
        allrows[f"{a}-{b}"] = [v for v in fresh if v["r"]["T"] and a <= v["r"]["T"] < b]
    report = {k: metrics(v) for k, v in allrows.items()}
    q = report["total"]
    recommend = (
        not any(report[k]["newFP"] for k in groups)
        and q["added"]["valid"] > 0
        and q["added"]["hit"] > 0
        and q["added"]["mae"] < 0.5
        and q["new"]["mae"] <= q["base"]["mae"]
    )
    reasons = Counter(v["why"] for v in fresh if v["r"]["T"] and not v["base"]["valid"])
    save(HERE / "Incertidumbre.json", calibration)
    save(
        HERE / "Resultados.json",
        dict(report=report, reasons=reasons, bootstrap=paired(fresh), recommend=recommend),
    )
    print(q, reasons, recommend)


if __name__ == "__main__":
    run()
