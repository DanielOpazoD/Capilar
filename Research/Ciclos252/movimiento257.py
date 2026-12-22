"""Diagnóstico posterior al cierre, sin selección de reglas ni estimaciones para uso clínico."""

import csv, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "Movimiento.csv"
T = ROOT.parents[1] / "build/ciclos252"


def read(path):
    return json.loads(path.read_text())


def generate():
    records = []
    for bank in ["Yestres", "Vestres"]:
        features = np.load(T / "entradas" / (bank + ".npz"))
        meta = read(T / "entradas" / (bank + ".json"))
        rows = read(ROOT / "lecturas" / (bank + ".json"))
        folder = T if bank == "Yestres" else T / "confirmacion"
        truth = read(folder / "banco/estres/reto.json")
        for a, b, v in zip(meta, rows, truth, strict=True):
            assert a["key"] == b["key"] == v["key"]
            j = a["index"]
            if b["T"] is None or j is None:
                continue
            when = b["256"]["t90"] if b["256"] else None
            records.append(
                dict(
                    bank=bank,
                    seed=a["seed"],
                    key=a["key"],
                    arm=v["arm90"],
                    contrast=a["contrast"],
                    true=a["T"],
                    onsetError=features["start"][j] - a["start"],
                    clock=features["t"][j],
                    median250=features["post"][j, 1],
                    q=features["rg"][j, 5],
                    p=b["scores"][1],
                    plateau=b["scores"][3],
                    via=b["via"],
                    reported=when,
                )
            )
    with SOURCE.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def study(rows):
    hands = defaultdict(dict)
    for r in rows:
        hands[r["seed"]][r["arm"]] = r
    out = {}
    for group in ("base", "alto", "todos"):
        chosen = [
            h
            for h in hands.values()
            if len(h) == 4
            and (
                group == "todos"
                or (float(h["limpio"]["contrast"]) == 1) == (group == "base")
            )
        ]
        for h in chosen:
            assert len({r["true"] for r in h.values()}) == 1

        def matrix(key):
            return np.array(
                [
                    [float(h[a][key]) for a in ("limpio", "luz", "movimiento", "ambos")]
                    for h in chosen
                ]
            )

        def effect(x):
            delta = 0.5 * (x[:, 2] + x[:, 3] - x[:, 0] - x[:, 1])
            rng = np.random.default_rng(257)
            weights = rng.dirichlet(np.ones(len(x)), 8000)
            return dict(
                mean=float(delta.mean()),
                interval=np.quantile(weights @ delta, [0.025, 0.975]).tolist(),
                abs=float(abs(delta).mean()),
                byArm=x.mean(0).tolist(),
            )

        rows_out = {k: effect(matrix(k)) for k in ["onsetError", "q", "p", "plateau"]}
        for k in ["clock", "median250"]:
            err = matrix(k) - matrix("true")
            rows_out[k] = effect(err)
            rows_out[k + "Error"] = effect(abs(err))
        out[group] = dict(hands=len(chosen), metrics=rows_out)
    additional = [
        dict(
            seed=r["seed"],
            arm=r["arm"],
            true=float(r["true"]),
            when=float(r["reported"]),
            onsetError=float(r["onsetError"]),
            clock=float(r["clock"]),
            median250=float(r["median250"]),
        )
        for r in rows
        if r["via"] == "adicional"
    ]
    return dict(groups=out, extra=additional)


if __name__ == "__main__":
    if "--generar" in sys.argv:
        generate()
    with SOURCE.open() as f:
        items = list(csv.DictReader(f))
    out = {
        k: study([r for r in items if r["bank"] == k]) for k in ("Yestres", "Vestres")
    }
    dest = ROOT / "Movimiento.json"
    if not dest.exists():
        dest.write_text(json.dumps(out, allow_nan=False, indent=1) + "\n")
    assert read(dest) == out
    for k, v in out.items():
        print(k, v["extra"])
        for name, r in v["groups"].items():
            m = r["metrics"]
            print(
                name,
                r["hands"],
                [
                    (j, round(m[j]["mean"], 4), np.round(m[j]["interval"], 4).tolist())
                    for j in ("clock", "clockError", "p")
                ],
            )
