"""Informe portátil de las decisiones y comparación pareada por mano."""

import csv
import functools
import json
import operator
from collections import Counter
from pathlib import Path

import numpy as np
from metricas287 import compare, read, report, resample

ROOT = Path(__file__).resolve().parent
NEW = ("examen", "confirmacion")
MODELS = ("244", "286", "292")
DEST = ROOT / "lecturas"


def metrics(rows):
    out = {v: report(rows, v) for v in MODELS}
    prior, now = out["244"], out["292"]
    out["extra"] = report([r for r in rows if not r["244"] and r["292"]], "292")
    out["lost"] = report([r for r in rows if r["244"] and not r["292"]], "244")
    out["newFP"] = sorted(
        {r["key"] for r in rows if compare(r, "292")[1] and not compare(r, "244")[1]}
    )
    valid = [r for r in rows if np.isfinite(compare(r, "292")[0])]
    covered, width, hands = [], [], {}
    for r in valid:
        v = r["292"]
        assert v["lo"] <= v["t90"] <= v["hi"]
        hit = v["lo"] <= r["T"] <= v["hi"]
        covered.append(hit)
        hands[r["seed"]] = hands.get(r["seed"], True) and hit
        width.append(v["hi"] - v["lo"])
    out["interval"] = {
        "n": len(width),
        "inside": sum(covered),
        "width": float(np.median(width)) if width else None,
        "hands": len(hands),
        "allCovered": sum(hands.values()),
    }
    out["reasons"] = dict(Counter(r["via"] for r in rows))
    if prior["valid"] and now["valid"]:
        out["passed"] = {
            "coverage": now["valid"] > prior["valid"],
            "hits": now["hit"] > prior["hit"],
            "precision": now["precision"] >= prior["precision"],
            "mae": now["mae"] <= prior["mae"],
            "large": now["large"] <= prior["large"],
            "fp": now["fp"] == 0,
            "interval": sum(covered) >= 0.9 * len(width),
        }
    return out


def write_csv(banks):
    with (ROOT / "Tomas293.csv").open("w", newline="") as f:
        table = csv.writer(f, lineterminator="\n")
        table.writerow(
            [
                "grupo",
                "mano",
                "clave",
                "escena",
                "guante",
                "camara",
                "referencia",
                "244",
                "286",
                "292",
                "inferior",
                "superior",
                "error",
                "FP",
                "decision",
                "falange",
                "halo",
                "propuesta",
                "margen_regional",
                "factor_contraste_simulado",
            ]
        )
        for group, rows in banks.items():
            for r in rows:
                err, fp = compare(r, "292")
                tick = r["292"] or {}
                table.writerow(
                    [
                        group,
                        r["seed"],
                        r["key"],
                        r["arm"],
                        r["glove"],
                        r["camera"],
                        r["T"],
                        *[(r[m] or {}).get("t90") for m in MODELS],
                        tick.get("lo"),
                        tick.get("hi"),
                        err if np.isfinite(err) else "",
                        int(fp),
                        r["via"],
                        *r.get("crossings", [None, None]),
                        r.get("proposal"),
                        r.get("score"),
                        r["contrast"],
                    ]
                )


def main():
    source = {p.stem: read(p) for p in sorted(DEST.glob("*.json"))}
    banks = {k: source.pop(k) for k in NEW}
    archive = functools.reduce(operator.iadd, source.values(), [])
    trial = functools.reduce(operator.iadd, banks.values(), [])
    assert len(source) == 49 and len(archive) == 33984
    assert all(
        len(g) == 768 and len({r["seed"] for r in g}) == 96 for g in banks.values()
    )
    assert len({r["sha"] for r in trial}) == len(trial) == 1536
    for k in ("seed", "key"):
        left, right, old = [{r[k] for r in rows} for rows in (*banks.values(), archive)]
        assert not (left & right or left & old or right & old)
    assert len({r["key"] for r in trial}) == len(trial)
    for rows in banks.values():
        assert Counter(
            int(2 * (r["T"] - 6)) for r in rows if r["T"] is not None
        ) == dict.fromkeys(range(4), 96)
        assert all(
            sum(1 for r in rows if r["seed"] == s) == 8
            for s in {r["seed"] for r in rows}
        )
    results = {}
    for k, rows in {**banks, "juntos": trial}.items():
        results[k] = metrics(rows)
        results[k]["effect"] = resample(rows, "244", "292")
    results["scenes"] = {
        k: metrics([r for r in trial if r["arm"] == k])
        for k in sorted({r["arm"] for r in trial})
    }
    results["gloves"] = {
        str(k): metrics([r for r in trial if r["glove"] == k]) for k in (True, False)
    }
    results["contrast"] = {
        k: metrics([r for r in trial if (r["contrast"] == 1) == base])
        for k, base in [("base", True), ("aumentado", False)]
    }
    results["speed"] = {
        str(i): metrics([r for r in trial if r["T"] and int(2 * (r["T"] - 6)) == i])
        for i in range(4)
    }
    results["archive"] = metrics(archive)
    # El usuario comunica ≥8 s. Un cruce real tardío puede tener una fecha
    # retrospectiva incorrecta incluso sin cumplir la definición de FP.
    results["eight"] = {}
    for label, rows in [("historial", archive), ("nuevo", trial)]:
        cuts = {}
        for model in MODELS:
            valid = [r for r in rows if np.isfinite(compare(r, model)[0])]
            cuts[model] = {
                "early": [r["key"] for r in valid if r["T"] >= 8 > r[model]["t90"]],
                "late": [r["key"] for r in valid if r[model]["t90"] >= 8 > r["T"]],
            }
        results["eight"][label] = cuts
        # Análisis exploratorio posterior, sin cambiar las decisiones congeladas.
        extra = [r for r in rows if r["via"] == "adicional"]
        uncertain = [r for r in extra if r["292"]["hi"] >= 8]
        results["eight"][label]["abstainIfUncertain"] = {
            "withheld": len(uncertain),
            "hitsLost": sum(int(compare(r, "292")[0] < 0.5) for r in uncertain),
            "errorsAvoided": sum(int(compare(r, "292")[0] >= 0.5) for r in uncertain),
            "earlyAvoided": sum(
                int(r["key"] in cuts["292"]["early"]) for r in uncertain
            ),
            "earlyMissed": sum(
                int(r["key"] in cuts["292"]["early"] and r["292"]["hi"] < 8)
                for r in extra
            ),
        }
    results["additionalErrors"] = [
        r for r in archive if r["via"] == "adicional" and compare(r, "292")[0] >= 0.5
    ]
    results["before287"] = metrics(
        [
            r
            for k, g in source.items()
            if k not in ("P173", "Pderiva", "Pestres", "Restres")
            for r in g
        ]
    )
    results["fast"] = metrics([r for r in archive if r["T"] is not None and r["T"] < 3])
    (sentinel,) = [r for r in archive if r["key"] == "7d09ca00952a4a5fd13b0700"]
    results["sentinel"] = sentinel
    light = read(ROOT / "Luz293.json")
    assert len({(r["arm"], r["key"]) for r in light}) == len(light) == 288
    originals = {r["key"]: r for r in source["Restres"]}
    groups = {
        k: [dict(originals[r["key"]], **r) for r in light if r["arm"] == k]
        for k in ["neutral", "ramp", "local"]
    }
    assert all(len(rows) == 96 for rows in groups.values())
    assert all(
        {r["key"] for r in rows} == {r["key"] for r in groups["neutral"]}
        for rows in groups.values()
    )
    results["light"] = {k: metrics(rows) for k, rows in groups.items()}
    results["light"]["original"] = metrics(
        [originals[r["key"]] for r in groups["neutral"]]
    )
    reasons = [
        k + "." + criterion
        for k in NEW
        for criterion, good in results[k]["passed"].items()
        if not good
    ]
    for k in groups:
        if results["light"][k]["292"]["fp"]:
            reasons.append("luz." + k)
    a = results["archive"]
    if a["newFP"]:
        reasons.append("archivo.fp")
    if a["292"]["large"] > a["244"]["large"]:
        reasons.append("archivo.grandes")
    if results["fast"]["lost"]["hit"]:
        reasons.append("archivo.rapidos")
    results["blocked"] = reasons
    write_csv(banks)
    (ROOT / "Resultado293.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    )
    for k in [*NEW, "juntos", "archive", "fast", *groups]:
        m = results[k] if k in results else results["light"][k]
        print(
            k,
            [(m[v]["valid"], m[v]["hit"], m[v]["fp"], m[v]["mae"]) for v in MODELS],
            m["interval"],
        )
    print("Bloqueos", reasons)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    main()
