"""Separar los errores propios del reloj de los cambios en selección."""

from comparar209 import ROOT, read, compare, report
import json
import numpy as np


def decompose(rows):
    positive = [r for r in rows if r["T"] is not None]
    measured = [r for r in positive if np.isfinite(compare(r, "208")[0])]
    failed = [r for r in measured if compare(r, "208")[0] >= 0.5]
    missed = [r for r in positive if not r["208"] and "forecast" in r]
    old = [r for r in positive if r["202"]]
    joint = [r for r in measured if r["202"]]
    before = report(old, "202")
    after = report(measured, "208")
    prior = report(joint, "202")
    now = report(joint, "208")

    def count(group):
        return dict(
            n=len(group),
            hit=sum(int(abs(r["proposal208"] - r["T"]) < 0.5) for r in group),
            large=sum(int(abs(r["proposal208"] - r["T"]) >= 1) for r in group),
        )

    def dates(group):
        return dict(
            n=len(group),
            early=sum(r["208"]["t90"] < r["T"] for r in group),
            bias=float(np.mean([r["208"]["t90"] - r["T"] for r in group]))
            if group
            else None,
        )

    def err(r, k):
        return abs(r[k]["t90"] - r["T"])

    return dict(
        positive=len(positive),
        lostTracking=sum("forecast" not in r for r in positive),
        accepted=dates(measured),
        errors=dates(failed),
        missed=count(missed),
        below=count([r for r in missed if r["score208"][0] <= read_rule["cross"]]),
        common=len(joint),
        better=sum(err(r, "208") < err(r, "202") for r in joint),
        worse=sum(err(r, "208") > err(r, "202") for r in joint),
        changes=dict(
            removal=prior["mae"] - before["mae"],
            date=now["mae"] - prior["mae"],
            addition=after["mae"] - now["mae"],
        )
        if joint
        else None,
    )


def historical(files):
    prior = ROOT.parent / "Ciclos198"
    example = read(prior / "Caso.json")
    now = {r["key"]: r for r in files}
    old = read(prior / "Lecturas.json")
    limit = read(prior / "Politica.json")["rule"]["cross"]
    cases = [
        now[r["key"]]
        for r in old
        if r["202"] and r["190"] and r["score202"][0] <= limit
    ]
    assert len(cases) == 7
    control = now[example["control"]["key"]]
    paired = now[example["paired"]["key"]]
    assert not control["T"] and paired["T"]
    return dict(
        control=control,
        paired=paired,
        group={k: report(cases, k) for k in ("202", "208")},
        keys=[r["key"] for r in cases],
    )


if __name__ == "__main__":
    read_rule = read(ROOT / "Politica.json")["rule"]
    rows = read(ROOT / "Lecturas.json")
    path = ROOT / "Balance.json"
    prior = read(ROOT / "Historico.json")
    data = read(path) if path.exists() else {}
    history = data.get("history") or historical(prior)
    assert history["control"] in prior and history["paired"] in prior
    assert history["group"] == {
        k: report([r for r in prior if r["key"] in history["keys"]], k)
        for k in ("202", "208")
    }
    result = dict(
        history=history,
        main=decompose(rows),
        slow=decompose([r for r in rows if r["bank"] == "estres"]),
    )
    if data:
        assert result == data
    else:
        path.write_text(
            json.dumps(result, indent=1, allow_nan=False, ensure_ascii=False) + "\n"
        )
    print(result["main"], result["slow"])
