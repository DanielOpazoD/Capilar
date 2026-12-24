"""Auditar únicamente el reloj auxiliar en la cohorte histórica 466."""

import json
from pathlib import Path
from collections import Counter
from statistics import mean, median
from mapas468 import WORK, bank
from relojes469 import predict

HERE = Path(__file__).resolve().parent


def rows():
    b = bank("466")
    for tag, seeds in b.GROUPS.items():
        surface = json.loads((WORK / f"superficie466{tag}.json").read_text())
        assert len(surface) == len(seeds) * 9
        for seed in seeds:
            for item in json.loads((b.ROOT / "meta" / f"{seed}.json").read_text()):
                r = {
                    k: item[k]
                    for k in [
                        "seed",
                        "key",
                        "T",
                        "case",
                        "limit",
                        "glove",
                        "neighbor",
                        "light",
                        "motion",
                        "crf",
                        "start",
                    ]
                }
                m = surface[r["key"]]
                yield dict(
                    **r,
                    local=predict(m),
                    surface=m["surface"],
                    central=m["center"]["rest"],
                )


def value(r, method):
    v = r["local"]
    if method == "central":
        return r["central"]["time"]
    if method in ("visible", "time"):
        return v[method]
    if method == "quality":
        return v["time"] if (v["score"] or 0) >= 0.4 else None
    if method == "stable":
        return v["time"] if v["stable"] else None
    raise ValueError("Método desconocido")


def report(rr, method):
    emitted = [r for r in rr if value(r, method) is not None]
    accepted = [r for r in emitted if r["T"] is not None]
    err = [value(r, method) - r["T"] for r in accepted]
    count = Counter(r["case"] for r in rr)
    number = Counter(r["case"] for r in emitted)
    under = [r for r in rr if r["T"] is not None and r["T"] < 8]
    paired = [r for r in accepted if r["central"]["time"] is not None]
    return dict(
        videos=len(rr),
        hands=len({r["seed"] for r in rr}),
        nComplete=count["llega"],
        nStopped=count["detenida"],
        nNull=count["nula"],
        timed=number["llega"],
        stopped=number["detenida"],
        null=number["nula"],
        hit=sum(abs(x) < 0.5 - 1e-9 for x in err),
        mae=mean(map(abs, err)) if err else None,
        bias=mean(err) if err else None,
        common=len(paired),
        commonCentralMAE=mean(abs(r["central"]["time"] - r["T"]) for r in paired)
        if paired
        else None,
        commonMAE=mean(abs(value(r, method) - r["T"]) for r in paired)
        if paired
        else None,
        eligible=len(under),
        point=sum(r["T"] < 8 and value(r, method) < 8 for r in accepted),
        wrongSide=sum((r["T"] < 8) != (value(r, method) < 8) for r in accepted),
    )


def audit_interval(rr):
    cases = [r for r in rr if r["T"] is not None and r["local"]["time"] is not None]
    finite = [r for r in cases if r["local"]["high"] is not None]
    return dict(
        timed=len(cases),
        both=len(finite),
        inside=sum(r["local"]["low"] <= r["T"] <= r["local"]["high"] for r in finite),
        medianWidth=median(r["local"]["high"] - r["local"]["low"] for r in finite)
        if finite
        else None,
    )


def grouping(rr):
    return {
        m: report(rr, m) for m in ("central", "visible", "time", "quality", "stable")
    } | dict(sensitivity=audit_interval(rr))


def main():
    data = list(rows())
    assert (
        len(data) == 648
        and len({r["seed"] for r in data}) == 72
        and len({r["key"] for r in data}) == 648
    )
    groups = {"total": data}
    for k in ["crf", "glove", "neighbor", "light", "motion"]:
        for val in sorted({r[k] for r in data}):
            groups[f"{k}_{val}"] = [r for r in data if r[k] == val]
    for a, b in [(0, 6), (6, 7), (7, 8), (8, 10)]:
        groups[f"t{a}_{b}"] = [r for r in data if r["T"] and a <= r["T"] < b]
    out = {key: grouping(rr) for key, rr in groups.items()}
    out["validZones"] = sum(r["local"]["valid"] for r in data)
    out["crossedZones"] = sum(r["local"]["crossed"] for r in data)
    out["stoppedApparent"] = [
        {k: r[k] for k in ["seed", "limit", "crf"]}
        | {k: r["local"][k] for k in ["time", "vote", "score", "stable"]}
        for r in data
        if r["case"] == "detenida" and r["local"]["time"] is not None
    ]
    (HERE / "Resultados469.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    for k in ("total", "crf_0", "crf_18", "crf_28", "t0_6", "t6_7", "t7_8", "t8_10"):
        print(
            k,
            [
                (
                    m,
                    d["timed"],
                    d["hit"],
                    round(d["mae"] or 0, 3),
                    d["stopped"],
                    d["null"],
                )
                for m, d in out[k].items()
                if m != "sensitivity"
            ],
        )
    print(out["total"]["time"], out["total"]["sensitivity"])


if __name__ == "__main__":
    main()
