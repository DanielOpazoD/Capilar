"""Evaluar un veto independiente sobre las predicciones cerradas sin reemplazar ninguna decisión de 71."""

import sys
import time

if __name__ == "__main__" and "--nuevas" in sys.argv:
    # Debe instalarse la raíz alternativa antes de importar lotes72.
    import confirmar72
    assert confirmar72.BASE.name == "confirmacion"

import torch
from capas66 import save
from evaluar61 import score
from evaluar70 import paired

from banco72 import HERE, ROOT, TEST
from evaluar72 import report
from inferir72 import load
from lotes72 import LEGACY, archive, raw, read, run, table
from politica72 import checked, decide
from politica_b72 import certify, verify
from robustez72 import compute, load_inputs
from senales72 import describe


def review(name, nets, cfg):
    old = []
    candidates = {}
    for r, b, p, h in table(name):
        e, why = decide(p.get("reference"), p.get("signal"), p["trial"], h, cfg)
        a = b or e
        if e and not b:
            candidates[r["key"]] = describe(p["reference"], p["signal"], p["trial"], h)
        old.append(
            dict(
                r=r,
                name=name,
                base=score(r, b),
                original=score(r, a),
                event=b,
                proposal=e,
                h=bool(h),
                why=why,
            )
        )
    checks = compute(nets, load_inputs(name, candidates))
    details = []
    for row in old:
        key = row["r"]["key"]
        event = row.pop("event")
        proposed = row.pop("proposal")
        if key in candidates:
            check = checks[key]
            why = certify(candidates[key], check)
            row["why"] = why or "adicional"
            if why is None:
                event = proposed
            details.append(
                dict(
                    key=key,
                    name=name,
                    check=check,
                    decision=row["why"],
                    T=row["r"]["T"],
                    t=proposed["t90"],
                )
            )
        row["new"] = score(row["r"], event)
        row["extra"] = bool(event and row["base"]["seconds"] is None)
        assert not row["extra"] or row["original"]["seconds"] == row["new"]["seconds"]
        assert not row["base"]["seconds"] or row["new"] == row["base"]
    return old, details


def summarize(rows):
    a = [
        dict(r, new=r["original"], extra=bool(r["original"]["seconds"] and not r["base"]["seconds"]))
        for r in rows
    ]
    result = report(rows)
    before = report(a)
    result.update(A=before["new"], addedA=before["added"], fpA=before["newFP"])
    return result


def main():
    verify()
    cfg = checked()
    torch.set_num_threads(2)
    nets = load()
    other = "--nuevas" in sys.argv
    keys = "B-confirmacion" if other else "B-regresion"
    assert (ROOT.name == "confirmacion") == other
    samples = []
    log = {}
    audit = []
    names = (*TEST, "reto") if other else (*TEST, "reto", *LEGACY)
    if other:
        for name in names:
            for _ in range(3600):
                if raw(name).is_file() and (
                    name == "reto" or (ROOT / (name + "-previo.json")).is_file()
                ):
                    break
                time.sleep(1)
            if not archive(name).exists():
                run(name, nets)
    for name in names:
        rows, d = review(name, nets, cfg)
        log[name] = summarize(rows)
        audit.extend(d)
        if name in TEST:
            samples.extend(rows)
        if name == "reto":
            assert len(rows) == 1024
            byMode = {
                mode: summarize([v for v in rows if v["r"]["mode"] == mode])
                for mode in sorted({v["r"]["mode"] for v in rows})
            }
        print(name, len(d), log[name]["added"]["valid"], log[name]["newFP"], flush=True)
    assert len(samples) == 1920 and len({r["r"]["seed"] for r in samples}) == 320
    seeds = {r["r"]["seed"] for r in samples}
    assert (
        seeds == set(range(3_000_001, 3_000_161)) | set(range(3_001_001, 3_001_161))
        if other
        else not any(i >= 3000000 for i in seeds)
    )
    total = summarize(samples)
    assert total["base"]["crossings"] == 640
    parts = {
        "6-7.5": lambda r: 6 <= r["T"] < 7.5,
        "7.5-9.5": lambda r: 7.5 <= r["T"] <= 9.5,
        "9+": lambda r: r["T"] >= 9,
        "guante": lambda r: r["glove"],
        "sinGuante": lambda r: not r["glove"],
        **{k: lambda r, k=k: r["mode"] == k for k in ("rebote", "completa", "residual")},
    }
    segments = {
        name: summarize([s for s in samples if s["r"]["T"] is not None and test(s["r"])])
        for name, test in parts.items()
    }
    verdict = dict(
        noNewFP=not any(g["newFP"] for g in log.values()),
        gain=total["added"]["valid"] > 0,
        hits=total["added"]["hit"] > 0,
        mae=total["added"]["mae"] is not None
        and total["added"]["mae"] < 0.5
        and total["new"]["mae"] <= total["base"]["mae"],
    )
    out = dict(
        confirmation=other,
        groups=log,
        combined=total,
        segments=segments,
        byMode=byMode,
        paired=paired(samples),
        verdict=verdict,
        details=audit,
    )
    if not other:
        prior = read(HERE / "Resultados.json")
        for name, m in log.items():
            ref = prior["stress"] if name == "reto" else prior["groups"][name]
            assert m["base"] == ref["base"] and m["A"] == ref["new"]
    save(HERE / (keys + ".json"), out)
    import csv

    with (HERE / (keys + ".csv")).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "serie id mano caso modo T90_simulado T90_71 T90_72A T90_72B fp_71 fp_72A fp_72B adicional error_s causa".split()
        )
        for a in samples:
            r = a["r"]
            w.writerow(
                [
                    a["name"],
                    r["key"],
                    r["seed"],
                    r["case"],
                    r["mode"],
                    r["T"],
                    *[a[k]["seconds"] for k in ("base", "original", "new")],
                    *[int(a[k]["fp"]) for k in ("base", "original", "new")],
                    int(a["extra"]),
                    a["new"]["error"],
                    "previo" if a["base"]["seconds"] else a["why"],
                ]
            )
    print(keys, verdict)


if __name__ == "__main__":
    main()
