"""Reproducción portátil de la comparación adicional, separada de la evaluación original."""

import csv
import json
from collections import Counter

from metricas370 import HERE, MAIN, bootstrap, compare, contrast, mark, read, tally
from politica369 import MODES

ALL = MODES + ("revisada",)


def records():
    with (HERE / "Confirmacion370R.csv").open() as f:
        rr = list(csv.DictReader(f))
    for r in rr:
        r["stats"] = {k: mark(r, k) for k in ALL}
    return rr


def revised_report(rr):
    slow = [r for r in rr if float(r["T"] or 0) >= 6]

    def scores(rs):
        return {k: tally(rs, k) for k in ALL}

    refs = ("base", "principal", "candidato")
    return {
        "all": scores(rr),
        "slow": scores(slow),
        "target": scores([r for r in slow if float(r["T"]) < 8]),
        "late": scores([r for r in slow if float(r["T"]) >= 8]),
        "common": {k: compare(slow, "revisada", k) for k in refs},
        "changes": {k: compare(rr, "revisada", k) for k in refs},
        "controls": dict(
            Counter(
                r["case"] + "." + r["light"]
                for r in rr
                if r["stats"]["revisada"].get("controlFP")
            )
        ),
    }


def main():
    rr = records()
    prev = read()
    assert (
        len(rr) == 520 == len({r["key"] for r in rr})
        and len({r["seed"] for r in rr}) == 120
    )
    for k in ("seed", "sha", "key"):
        assert not {r[k] for r in rr} & {r[k] for r in prev}
    bank = {s: [r for r in rr if r["tag"] == s] for s in (*MAIN, "estres")}
    assert list(map(len, bank.values())) == [160, 160, 200]
    bank["principal"] = bank["examen"] + bank["replica"]
    groups = {k: revised_report(v) for k, v in bank.items()}
    s = groups["principal"]["slow"]
    rules = {
        "more": s["revisada"]["valid"] > s["principal"]["valid"],
        "hits": s["revisada"]["joint"] > s["principal"]["joint"],
        "mae": s["revisada"]["mae"] < s["principal"]["mae"],
    }
    for bankname in ("examen", "replica", "estres"):
        g = groups[bankname]
        rules["safe_" + bankname] = all(
            c[t] == 0
            for c in g["changes"].values()
            for t in ("plus_fp", "plus_under", "plus_over")
        )
    d = {
        "groups": groups,
        "unique": len({r["sha"] for r in rr}),
        "gate": dict(rules, passed=all(rules.values())),
        "contrast": {k: contrast(v) for k, v in bank.items()},
        "bootstrap": {
            "slow": bootstrap(
                bank["principal"], True, ("base", "principal", "candidato", "revisada")
            )
        },
    }
    (HERE / "Resultados370R.json").write_text(
        json.dumps(d, allow_nan=False, indent=2, ensure_ascii=False) + "\n"
    )
    alerts = []
    for r in rr:
        flags = {
            k: next(
                (
                    v
                    for v in ("under", "over", "early", "controlFP")
                    if r["stats"][k].get(v)
                ),
                "",
            )
            for k in ALL
        }
        if any(flags.values()):
            alerts.append(
                {
                    **{
                        k: r[k]
                        for k in (
                            "group",
                            "seed",
                            "key",
                            "T",
                            "case",
                            "limit",
                            "reason",
                            "revision",
                            "light",
                        )
                    },
                    **flags,
                }
            )
    with (HERE / "Alarmas370R.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(alerts[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(alerts)
    return d


if __name__ == "__main__":
    print(main()["gate"])
