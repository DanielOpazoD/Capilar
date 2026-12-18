"""Comparación por película. La confirmación contiene dos bloques nuevos evaluados conjuntamente."""

import sys
from collections import Counter, defaultdict

import torch
from capas66 import save
from evaluar61 import score

from banco73 import HERE, ROOT
from evaluar73 import combine, dump, evaluate, flat, report, verdict
from inferir73 import load, run
from politica73 import check
from politica_b73 import propose, verify
from preparar73 import BANKS, NAMES

BANKS["repite2"] = (ROOT / "repite2", NAMES)
PAST = ("historico", "inicial", "segunda", "examen")
NEW = ("repite", "repite2")


def compare(group, cfg):
    for r in evaluate(group, cfg):
        prev = r["old"]
        a = r["judged"]["73"]
        y, why = (prev, "conservada") if prev else propose(r["x"], r["startFound"])
        b = score(r, y)
        assert not prev or b == r["judged"]["71"]
        assert not y or 0 < y["t90"] <= 10
        r["judged"]["73"] = b
        yield dict(
            r,
            why=why,
            priorA=a,
            added=not prev and bool(y),
            more=bool(b["fp"] and not prev),
        )


def export(r):
    fields = flat(r)
    x = r["x"] or {}
    return dict(
        {k.replace("_73", "_73B"): v for k, v in fields.items()},
        t90_73=r["priorA"]["seconds"],
        fp_73=int(r["priorA"]["fp"]),
        amplitud_temporal=x.get("width"),
        pasa_filtro=int(bool(x)),
    )


def summary(rows):
    cases = [
        r for r in rows if r["name"] not in ("reto", "estres") and r["T"] is not None
    ]
    out = Counter("ya medido" if r["old"] else r["why"] for r in cases)
    return dict(
        crossings=len(cases),
        breakdown=dict(out),
        potential=sum(r["x"] is not None and not r["old"] for r in cases),
    )


def evaluate_all(final):
    verify()
    cfg = check()
    results = {}
    hands = {}
    cases = []
    for key in (*PAST, "desarrollo", "control"):
        data = list(compare(key, cfg))
        hands[key] = {r["seed"] for r in data}
        if key in PAST:
            results[key] = combine(key, data)
            cases.extend(data)
        else:
            results[key] = dict(
                groups={
                    name: report([r for r in data if r["name"] == name])
                    for name in BANKS[key][1]
                },
                combined=report(data),
            )
        results[key]["access"] = summary(data)
        print(key, results[key]["combined"]["extra"], flush=True)
    if final:
        torch.set_num_threads(3)
        nets = load()
        together = []
        for block in NEW:
            run(block, nets)
            data = list(compare(block, cfg))
            seeds = {r["seed"] for r in data}
            assert len(seeds) == 160 and not any(seeds & v for v in hands.values())
            hands[block] = seeds
            assert len(data) == 1472
            counter = defaultdict(list)
            for r in data:
                if r["name"] != "reto":
                    counter[r["seed"]].append(r)
            assert len(counter) == 160 and all(
                len(s) == 6 and sum(r["T"] is not None for r in s) == 2
                for s in counter.values()
            )
            together.extend(data)
        results["confirmacion"] = combine(NEW[0], together)
        g = results["confirmacion"]
        g["access"] = summary(together)
        g["blocks"] = {
            key: report(
                [r for r in together if r["name"] != "reto" and r["group"] == key]
            )
            for key in NEW
        }
        assert g["groups"]["reto"]["71"]["controls"] == 1024
        cases.extend(together)
        checks = verdict({**results, "regresion73": results["examen"], "examen": g})
        compact = []
        for cohort, items in results.items():
            for group, subset in [
                ("principal", {"todos": items["combined"]}),
                ("serie", items["groups"]),
                ("segmento", items.get("segments", {})),
                ("luz", items.get("stress", {})),
                ("bloque", items.get("blocks", {})),
            ]:
                for key, row in subset.items():
                    for label in ("71", "72B", "73"):
                        compact.append(
                            dict(
                                cohorte=cohort,
                                clase=group,
                                grupo=key,
                                motor="73B" if label == "73" else label,
                                **row[label],
                            )
                        )
        dump(HERE / "RendimientoB.csv", compact)
        save(
            HERE / "Confirmacion.json",
            dict(
                results=results,
                columns={"73": "73B"},
                checks=checks,
                passed=all(checks.values()),
                clinical=False,
                swift=False,
            ),
        )
        print(g["combined"], checks, flush=True)
    else:
        save(ROOT / "previaB.json", results)
    dump((HERE if final else ROOT) / "ComparacionB.csv", [export(r) for r in cases])


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--previa"]):
        raise ValueError("Opción desconocida")
    evaluate_all(len(sys.argv) == 1)
