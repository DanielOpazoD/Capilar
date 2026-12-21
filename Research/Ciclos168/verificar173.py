"""Auditoría sin dependencias externas de las cifras principales y los dos retos."""

import json, sys, csv
from sello172 import ROOT, check

sys.path.insert(0, str(ROOT / "auditoria"))
from medir import score, audit

OUT = ROOT / "r173"
suffix = {"173": "", "deriva": "Deriva", "estres": "Estres"}
methods = (
    "origin",
    "base",
    "prev",
    "last",
    "reference",
    "prior148",
    "rescue",
    "prior154",
    "prior160",
    "prior166",
    "event",
)


def read(name):
    return json.loads((OUT / name).read_text())


def stats(rows, k):
    z = [score(r, r[k]) for r in rows]
    errors = [s["error"] for s in z if s["valid"]]
    return dict(
        positive=sum(r["T"] is not None for r in rows),
        controls=sum(r["T"] is None for r in rows),
        valid=len(errors),
        large=sum(e >= 1 for e in errors),
        hit=sum(e < 0.5 for e in errors),
        fp=sum(s["fp"] for s in z),
        early=sum(s["early"] for s in z),
        bias=(
            sum(r[k]["t90"] - r["T"] for r, s in zip(rows, z) if s["valid"])
            / len(errors)
            if errors
            else None
        ),
        mae=sum(errors) / len(errors) if errors else None,
        fpKeys=sorted(r["key"] for r, s in zip(rows, z) if s["fp"]),
    )


def measure(rows, bank):
    def table(rr):
        return {m: stats(rr, m) for m in methods}

    allrows = table(rows)
    new = {
        k: sorted(set(allrows["event"]["fpKeys"]) - set(allrows[k]["fpKeys"]))
        for k in methods[:-1]
    }
    pairs = [[score(r, r[k]) for k in ("base", "event")] for r in rows]
    common = [(a, b) for a, b in pairs if a["valid"] and b["valid"]]
    commonStats = dict(
        n=len(common),
        gained=sum(not a["hit"] and b["hit"] for a, b in common),
        lost=sum(a["hit"] and not b["hit"] for a, b in common),
        delta=(
            sum(b["error"] - a["error"] for a, b in common) / len(common)
            if common
            else None
        ),
    )
    details = dict(
        all=allrows,
        new=new,
        middle=table([r for r in rows if 6 <= (r["T"] or 0) < 8]),
        slow=table([r for r in rows if (r["T"] or 0) >= 6]),
        common=commonStats,
        missing=sum(r["idx"] is None for r in rows),
    )
    if bank == "173":
        details["audit"] = audit(rows)
    else:
        conditions = (
            ["original", "deriva"]
            if bank == "deriva"
            else ["limpio", "luz", "movimiento", "ambos"]
        )
        details["conditions"] = {
            label: table([r for r in rows if r["slot"] // 2 == i])
            for i, label in enumerate(conditions)
        }
    return details


def dictamen():
    tests = {k: read(f"Medidas{v}.json") for k, v in suffix.items()}
    checks = {}
    for bank, scope in [("173", "all"), ("173", "middle"), ("estres", "middle")]:
        t = tests[bank][scope]
        a, b = t["base"], t["event"]
        name = bank + "." + scope + "."
        mid = scope == "middle"
        for metric in ("valid", "hit"):
            checks[name + metric] = (
                b[metric] > a[metric]
                if mid and metric == "hit"
                else b[metric] >= a[metric]
            )
        checks[name + "large"] = b["large"] <= a["large"]
        checks[name + "mae"] = bool(a["valid"] and b["valid"] and b["mae"] <= a["mae"])
        delta = b["hit"] * a["valid"] - a["hit"] * b["valid"]
        checks[name + "precision"] = delta > 0 if mid else delta >= 0
    for bank, ref in [
        (b, r) for b in ("173", "estres") for r in ("prior154", "prior160", "prior166")
    ]:
        t = tests[bank]["all"]
        a, b = t[ref], t["event"]
        name = bank + ".vs" + ref[-3:] + "."
        for metric in ("valid", "hit"):
            checks[name + metric] = b[metric] >= a[metric]
        checks[name + "large"] = b["large"] <= a["large"]
        checks[name + "mae"] = bool(a["valid"] and b["valid"] and b["mae"] <= a["mae"])
        checks[name + "precision"] = b["hit"] * a["valid"] >= a["hit"] * b["valid"]
    allrows = sum([read(f"Lecturas{v}.json") for v in suffix.values()], [])
    p, q = stats(allrows, "prior166"), stats(allrows, "event")
    checks.update(
        more=q["valid"] > p["valid"],
        better=q["hit"] * p["valid"] > p["hit"] * q["valid"],
        lower=q["mae"] <= p["mae"] if q["valid"] and p["valid"] else False,
        safe=q["large"] <= p["large"],
    )
    safety = all(not any(d["new"].values()) for d in tests.values())
    return dict(
        passAll=safety and all(checks.values()),
        criteria=checks,
        noNewFP=safety,
        new={k: v["new"] for k, v in tests.items()},
    )


def verify():
    if not __debug__:
        raise RuntimeError("Ejecutar con comprobaciones activas")
    check()
    allhands = set()
    keys = set()
    for bank, tag in suffix.items():
        rr = read(f"Lecturas{tag}.json")
        hands = {r["seed"] for r in rr}
        assert len(hands) == (48 if bank == "deriva" else 96)
        assert not allhands & hands
        allhands |= hands
        size = {"173": 10, "deriva": 4, "estres": 8}[bank]
        assert len(rr) == size * len(hands)
        assert len({(r["seed"], r["slot"]) for r in rr}) == len(rr) and all(
            r["slot"] in range(size) for r in rr
        )
        csvrows = list(csv.reader((OUT / f"Lecturas{tag}.csv").open()))[1:]
        assert len(csvrows) == len(rr)
        gate = read(f"Confirmacion{tag}.json")
        assert len(gate) == len(rr)
        for r, line, decision in zip(rr, csvrows, gate):
            assert decision == dict(key=r["key"], confirmed=bool(r["event"]))
            assert (
                r["key"] not in keys
                and line[1] == r["key"]
                and r["base"] == r["anchor"]
            )
            keys.add(r["key"])
            for j, m in enumerate(methods):
                assert line[6 + j] == ("" if not r[m] else str(r[m]["t90"]))
            assert not score(r, r["event"])["future"]
            if r["idx"] is not None:
                diagnostic = r["diagnostic"]
                assert bool(r["event"]) == (
                    diagnostic["persistent"]
                    and diagnostic["anatomy"]["accepted"]
                    and diagnostic["beforeAnatomy"]
                    and not diagnostic["clocks"]["falseEnd"]
                )
                assert bool(diagnostic["clocks"]) == (
                    diagnostic["beforeAnatomy"] and diagnostic["anatomy"]["accepted"]
                )
                assert bool(diagnostic["beforeAnatomy"]) == (
                    (
                        diagnostic["strict"]
                        or (diagnostic["eligible"] and diagnostic["margin"] > 0)
                    )
                    and not diagnostic["veto"]
                )
                assert diagnostic["strict"] == bool(r["prior154"])
                assert diagnostic["previous"] == bool(r["last"])
                if r["event"]:
                    assert abs(r["event"]["at"] - r["onset"] - 9.9) < 1e-6
                    assert 0.5 <= r["event"]["t90"] <= 9.75
            if r["idx"] is None:
                assert r["event"] is None
        assert read(f"Medidas{tag}.json") == measure(rr, bank)
        print(bank, len(rr), len(hands), "verificado", flush=True)
    assert len(allhands) == 240 and len(keys) == 1920
    manifest = json.loads((ROOT / "simulador/IntegridadGlobal.json").read_text())
    assert manifest["hands"] == len(allhands) and manifest["videos"] == len(keys)
    assert read("Dictamen.json") == dictamen()

    print("Cumple", dictamen()["passAll"])


if __name__ == "__main__":
    verify()
