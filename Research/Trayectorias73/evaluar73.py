"""Comparación pareada. La política de decisión solo recibe los datos de la película actual."""

import csv
from collections import Counter, defaultdict

import numpy as np
import torch
from capas66 import save
from evaluar61 import score, stats

from banco73 import HERE, ROOT
from inferir73 import load, run
from politica73 import check, decide, strength
from preparar73 import BANKS
from seleccion73 import records

VERSIONS = ("71", "72B", "73")


def evaluate(group, cfg):
    for name in BANKS[group][1]:
        for r in records(group, name):
            a = r["old"]
            event, why = (
                (a, "conservada") if a else decide(r["x"], r["startFound"], cfg)
            )
            events = [a, r["alternative"], event]
            judged = {k: score(r, e) for k, e in zip(VERSIONS, events, strict=True)}
            assert not a or a == event == events[1]
            assert event is None or np.isfinite(event["t90"]) and 0 < event["t90"] <= 10
            yield dict(
                r,
                judged=judged,
                added=bool(not a and event),
                why=why,
                more=bool(judged["73"]["fp"] and not judged["71"]["fp"]),
            )


def report(rows):
    total = {k: stats([(r, r["judged"][k]) for r in rows]) for k in VERSIONS}
    total["extra"] = stats([(r, r["judged"]["73"]) for r in rows if r["added"]])
    total["newFP"] = sum(r["more"] for r in rows)
    total["hands"] = len({r["seed"] for r in rows})
    total["reasons"] = dict(Counter(r["why"] for r in rows))
    assert total["newFP"] == total["extra"]["fp"]
    return total


def intervals(rows):
    # Remuestrear individuos, conservando juntos sus seis videos.
    box = defaultdict(lambda: np.zeros(7))
    for r in rows:
        a, b = r["judged"]["71"], r["judged"]["73"]
        box[r["seed"]] += [
            r["T"] is not None,
            a["valid"],
            b["valid"],
            a["hit"],
            b["hit"],
            a["error"] or 0,
            b["error"] or 0,
        ]
    m = np.stack(list(box.values()))
    idx = np.random.default_rng(7356).integers(0, len(m), (5000, len(m)))
    y, a, b, h, k, e, f = m[idx].sum(1).T
    good = (a > 0) & (b > 0)

    def ci(v):
        return np.quantile(v, [0.025, 0.975]).tolist() if len(v) else []

    return dict(
        hands=len(m),
        draws=5000,
        coveragePoints=ci(100 * (b - a) / y),
        reliablePoints=ci(100 * (k - h) / y),
        maeSeconds=ci((f[good] / b[good] - e[good] / a[good])),
    )


def flat(r):
    v = dict(
        cohorte=r["group"],
        serie=r["name"],
        id=r["key"],
        mano=r["seed"],
        tipo=r["case"],
        modo=r["mode"],
        guante=r["glove"],
        ley=r["law"],
        T90_real=r["T"],
        inicio_real=r["start"],
        inicio_estimado=r["startFound"],
        estado=r["why"],
        adicional=int(r["added"]),
        fp_nuevo=int(r["more"]),
    )
    for k, b in r["judged"].items():
        v.update(
            {
                label + "_" + k: value
                for label, value in (
                    ("t90", b["seconds"]),
                    ("valida", int(b["valid"])),
                    ("acierto", int(b["hit"])),
                    ("fp", int(b["fp"])),
                    ("error", b["error"]),
                    ("prematura", int(b["early"])),
                )
            }
        )
    x = r["x"]
    for name in (
        "new",
        "step",
        "span",
        "offset",
        "unct",
        "rb",
        "primary",
        "robust",
        "prior",
        "clock",
        "risk",
    ):
        v[name] = x[name] if x else None
    v["evidencia"] = strength(x) if x else None
    return v


def dump(path, items):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(items[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(items)


def combine(group, rows):
    by = {k: report([v for v in rows if v["name"] == k]) for k in BANKS[group][1]}
    if group == "historico":
        return dict(groups=by, combined=report(rows))
    cases = [r for r in rows if r["name"] != "reto"]
    assert len(cases) == 1920 and len(set(r["seed"] for r in cases)) == 320
    assert len({r["key"] for r in rows}) == len(rows) == 2944
    assert sum(r["T"] is not None for r in cases) == 640
    yes = [v for v in cases if v["T"] is not None]
    segments = {
        k: report([v for v in yes if f(v)])
        for k, f in {
            "6-7.5": lambda r: r["T"] < 7.5,
            "7.5-9.5": lambda r: r["T"] >= 7.5,
            "9+": lambda r: r["T"] >= 9,
            "con guante": lambda r: r["glove"],
            "sin guante": lambda r: not r["glove"],
            "con rebote": lambda r: r["mode"] == "rebote",
            "sin rebote": lambda r: r["mode"] != "rebote",
            "simple": lambda r: r["law"] == "simple",
            "doble": lambda r: r["law"] == "doble",
            "pausa": lambda r: r["law"] == "pausa",
        }.items()
    }
    control = {
        k: report([r for r in rows if r["name"] == "reto" and r["mode"] == k])
        for k in ("pulso_local", "deriva", "movimiento", "imitacion")
    }
    return dict(
        groups=by,
        combined=report(cases),
        segments=segments,
        intervals=intervals(cases),
        stress=control,
    )


def verdict(results):
    overall = results["examen"]["combined"]
    a = overall["71"]
    b = overall["73"]
    extra = overall["extra"]
    return dict(
        coverage=b["valid"] > a["valid"],
        accuracy=b["hit"] > a["hit"],
        mae=b["mae"] is not None and (a["mae"] is None or b["mae"] <= a["mae"]),
        added=extra["mae"] is not None and extra["mae"] < 0.5,
        precision=b["precision"] is not None
        and b["precision"] >= (a["precision"] or 0),
        safety=all(
            d["newFP"] == 0 for g in results.values() for d in g["groups"].values()
        ),
    )


def main():
    cfg = check()
    torch.set_num_threads(3)
    models = load()
    results = {}
    seen = set()
    for group in ("historico", "inicial", "segunda", "examen"):
        run(group, models)
        rows = list(evaluate(group, cfg))
        if group != "historico":
            seeds = {r["seed"] for r in rows}
            assert not (seeds & seen)
            seen.update(seeds)
        results[group] = combine(group, rows)
        c = results[group]["combined"]
        print(
            group,
            [
                (v, c[v]["valid"], c[v]["hit"], c[v]["fp"], c[v]["mae"])
                for v in VERSIONS
            ],
            sum(r["more"] for r in rows),
            flush=True,
        )
        dump(HERE / (group + ".csv"), [flat(r) for r in rows])
        save(ROOT / (group + "-resumen.json"), results[group])
    compact = []
    for group, g in results.items():
        for category, parts in [
            ("principal", {"todos": g["combined"]}),
            ("serie", g["groups"]),
            ("segmento", g.get("segments", {})),
            ("luz", g.get("stress", {})),
        ]:
            for part, r in parts.items():
                for version in VERSIONS:
                    compact.append(
                        dict(
                            cohorte=group,
                            clase=category,
                            grupo=part,
                            motor=version,
                            **r[version],
                        )
                    )
    dump(HERE / "Rendimiento.csv", compact)
    tests = verdict(results)
    print(tests)
    save(
        HERE / "Resultados.json",
        dict(
            results=results,
            checks=tests,
            passed=all(tests.values()),
            clinical=False,
            swift=False,
        ),
    )


if __name__ == "__main__":
    main()
