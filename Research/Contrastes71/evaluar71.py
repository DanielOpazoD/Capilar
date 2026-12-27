"""Evaluación cerrada por identidad. Incluye películas que no se pudieron seguir."""

import csv
from collections import Counter

import numpy as np
from banco70 import HERE as R70
from capas66 import save
from evaluar61 import score, stats
from evaluar70 import paired

from banco71 import HERE, TEST
from bandas71 import audit, intervals, summarize
from historico71 import LEGACY
from lotes71 import read, table
from politica71 import checked, decide


def batch(name, cfg):
    for r, b, p, y in table(name, with_truth=name in TEST):
        q = p["trial"]
        v = p["reference"]
        event, why = decide(v, p["signal"], q, cfg)
        parts = summarize(q) if q else None
        bands = intervals(parts, cfg["calibration"]) if q else None
        screen = None
        if q and np.mean(q["z"]) > 0:
            screen = dict(t90=parts["t"][0], at=v["start"] + 9.90)
        if event:
            assert 0 < event["t90"] < 9.9 and abs(event["at"] - v["start"] - 9.9) < 1.0e-7
        new = b or event
        if b:
            assert b is new
        yield dict(
            name=name,
            r=r,
            base=score(r, b),
            new=score(r, new),
            candidate=score(r, event),
            raw=score(r, screen),
            state=p["state"],
            why=why,
            detected=v and v["start"],
            q=q,
            s=p["signal"],
            target=y,
            bands=bands,
            extra=bool(event and not b),
            value=event and event["evidence"],
        )


def metrics(data):
    def report(key, rows):
        return stats([(v["r"], v[key]) for v in rows])

    m = {k: report(k, data) for k in ("base", "new", "candidate", "raw")}
    m["added"] = report("new", [v for v in data if v["extra"]])
    m["hands"] = len({v["r"]["seed"] for v in data})
    m["newKeys"] = [v["r"]["key"] for v in data if v["new"]["fp"] and not v["base"]["fp"]]
    m["newFP"] = len(m["newKeys"])
    m["missing"] = sum(v["s"] is None for v in data)
    for k in ("valid", "hit", "fp"):
        assert m["new"][k] == m["base"][k] + m["added"][k]
    assert m["newFP"] == m["added"]["fp"]
    return m


def export(data):
    with (HERE / "Decisiones.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "grupo id mano tipo modo t90_real retirada_real retirada_estimada t90_70 t90_71 fp_previo fp_actual agrega error_s estado motivo deficit_med deficit_inf deficit_sup verde_med verde_inf verde_sup minimo_med t_red t_inf t_sup margen".split()
        )
        for v in data:
            r = v["r"]
            line = [
                v["name"],
                r["key"],
                r["seed"],
                r["case"],
                r.get("mode"),
                r["T"],
                r["start"],
                v["detected"],
                v["base"]["seconds"],
                v["new"]["seconds"],
                int(v["base"]["fp"]),
                int(v["new"]["fp"]),
                int(v["extra"]),
                v["new"]["error"],
                v["state"],
                v["why"],
            ]
            for k in ("d", "g", "m", "t"):
                for tag in ("center",) if k == "m" else ("center", "lo", "hi"):
                    line.append(v["bands"][k][tag] if v["bands"] else None)
            line.append(v["value"])
            w.writerow([round(a, 6) if isinstance(a, float) else a for a in line])


def counterfactual(rows):
    # Exigir pares completos y usar la nula de ESA mano únicamente al puntuar.
    pairs = []
    assert len(rows) % 6 == 0
    for i in range(0, len(rows), 6):
        group = rows[i : i + 6]
        assert len({v["r"]["seed"] for v in group}) == 1 and group[4]["r"]["case"] == "nulo"
        if not group[4]["q"]:
            continue
        for j in (0, 2):
            yes, no = group[j : j + 2]
            if not yes["q"] or not no["q"]:
                continue
            assert yes["r"]["T"] and no["r"]["T"] is None
            actual = np.array([v["q"]["measured"] for v in (yes, no, group[4])]).T
            ideal = np.array([v["target"]["sequence"] for v in (yes, no)]).T
            gap = actual[-5:, 1].mean() - actual[-5:, 0].mean()
            camera = []
            d = []
            for k, row in enumerate((yes, no)):
                q = row["q"]
                pred = np.array(q["camera"])
                other = 1 - k
                err = np.abs(pred - actual)
                copy = np.abs(actual[:, k, None] - actual)
                camera.append(
                    [
                        err[:, 2].mean(),
                        copy[:, 2].mean(),
                        err[-5:, other].mean(),
                        copy[-5:, other].mean(),
                        pred[-5:, 1].mean() - pred[-5:, 0].mean(),
                        float(q["distance"][k] < q["distance"][other]),
                    ]
                )
                d.append(np.abs(np.array(q["alternatives"])[-5:, other] - ideal[-5:, other]).mean())
            pairs.append(
                dict(
                    t=yes["r"]["T"],
                    gap=gap,
                    camera=np.mean(camera, 0),
                    d=np.mean(d),
                    order70=np.mean(yes["s"]["z"]) > np.mean(no["s"]["z"]),
                    order71=np.mean(yes["q"]["z"]) > np.mean(no["q"]["z"]),
                    green70=np.mean(np.array(yes["s"]["g"])[:, 1])
                    < np.mean(np.array(no["s"]["g"])[:, 1]),
                    green71=yes["bands"]["g"]["center"] < no["bands"]["g"]["center"],
                )
            )
    result = {}
    for low, high in ((6.0, 9.5), (6.0, 7.5), (7.5, 9.0), (9.0, 9.5)):
        part = [v for v in pairs if low <= v["t"] < high]
        if not part:
            continue
        a = np.stack([v["camera"] for v in part])
        gap = np.array([v["gap"] for v in part])
        result[str(low) + "-" + str(high)] = dict(
            pairs=len(part),
            observedGap=float(gap.mean()),
            predictedGap=float(a[:, 4].mean()),
            gapError=float(abs(gap - a[:, 4]).mean()),
            correlation=float(np.corrcoef(gap, a[:, 4])[0, 1])
            if len(part) > 1 and np.std(gap) > 0 and np.std(a[:, 4]) > 0
            else None,
            nullError=float(a[:, 0].mean()),
            copyNull=float(a[:, 1].mean()),
            altError=float(a[:, 2].mean()),
            copyAlt=float(a[:, 3].mean()),
            nearest=float(a[:, 5].mean()),
            **{
                k: float(np.mean([v[k] for v in part]))
                for k in ("d", "order70", "order71", "green70", "green71")
            },
        )
    return result


def main():
    rule = checked()
    past = read(R70 / "Resultados.json")["report"]
    groups = {}
    for name in (*TEST, *("prev-" + j for j in LEGACY)):
        group = list(batch(name, rule))
        groups[name] = group
        if name.startswith("prev-"):
            prior = metrics(group)["base"]
            old = past[name[5:]]["new"]
            for k in ("valid", "hit", "fp", "early", "crossings", "total"):
                assert prior[k] == old[k], (name, k, prior[k], old[k])
        print(name, metrics(group)["added"], flush=True)
    fresh = groups["examen"] + groups["replica"]
    back = sum((groups["prev-" + n] for n in LEGACY), [])
    export(fresh + back)
    assert len({v["r"]["key"] for v in fresh + back}) == len(fresh + back)
    by = {**groups, "total": fresh, "historico": back}
    for low, hi in ((6.0, 7.5), (7.5, 9.5), (9.0, 9.5)):
        by[str(low) + "-" + str(hi)] = [v for v in fresh if low <= (v["r"]["T"] or 0) < hi]
    for key in ("mode", "glove", "auto", "fingers", "law", "condition", "amplitude"):
        for value in sorted({v["r"][key] for v in fresh}):
            by[key + "=" + str(value)] = [v for v in fresh if v["r"][key] == value]
    report = {k: metrics(g) for k, g in by.items()}
    m = report["total"]
    ok = (
        not any(report[k]["newFP"] for k in groups)
        and m["added"]["valid"] > 0
        and m["added"]["hit"] > 0
        and m["added"]["mae"] < 0.5
        and m["new"]["mae"] <= (m["base"]["mae"] or 0)
    )
    why = Counter(v["why"] for v in fresh if v["r"]["T"] and not v["base"]["valid"])
    save(
        HERE / "Resultados.json",
        dict(report=report, reasons=why, bootstrap=paired(fresh), passesMain=ok),
    )
    by["añadidas"] = [v for v in fresh if v["extra"]]
    by["cruces"] = [v for v in fresh if v["r"]["T"]]
    by["controles"] = [v for v in fresh if not v["r"]["T"]]
    save(
        HERE / "Incertidumbre.json",
        {k: audit(a) for k, a in by.items() if not k.startswith("prev-") and k != "historico"},
    )
    save(HERE / "Contrafactuales.json", counterfactual(fresh))
    print(ok, m, why, flush=True)


if __name__ == "__main__":
    main()
