"""Laboratorio local. Dibujar perfiles reales del experimento, sin interpolar predicciones."""

from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def load(p):
    return json.loads((ROOT / p).read_text())


def panel():
    banks = {"Principal": "", "Luz": "Deriva", "Lentos": "Estres"}
    metrics = {k: load(f"r155/Medidas{v}.json")["all"] for k, v in banks.items()}
    entries = load("r150/Codec.json")
    clips = load("r150/Trazas.json")
    results = load("r150/Comparacion.json")
    accepted = load("r155/Dictamen.json")["passAll"]
    risky = any(
        d["newVs27"] or any(d["new"].values()) for d in results["results"].values()
    )
    altered = any(
        d["current"]["fp"] for d in load("r155/Intervenciones.json")["trials"].values()
    )
    content = dict(
        metrics=metrics,
        cases=clips,
        comparisons=results["results"],
        passed=accepted and not risky and not altered,
    )
    assert len(entries) == len(clips) == 96
    value = json.dumps(
        content, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).replace("</", "<\\/")
    (ROOT / "Panel.html").write_text(
        (ROOT / "plantilla.html").read_text().replace("__LAB__", value)
    )


def prepare():
    from parejas150 import read_rows, labels, write, folder

    entries = load("r150/Codec.json")
    curves = json.loads((folder / "traces.json").read_text())
    keys = [k for item in entries for k in item["keys"]]
    rows = {k: read_rows(k, keys) for k in labels}
    cases = []
    for ix, item in enumerate(entries):
        positive, negative = rows["crf27"][2 * ix : 2 * ix + 2]

        def one(r, k):
            t = curves[k].get(r["key"])
            return dict(
                free=[round(a, 4) for a in t["free"]] if t else None,
                fixed=[round(a, 4) for a in t["fixed"]] if t else None,
                registered=r["idx"] is not None,
                y=round(r["event"]["t90"], 5) if r["event"] else None,
            )

        data = {
            k: [one(r, k) for r in rr[2 * ix : 2 * ix + 2]] for k, rr in rows.items()
        }
        cases.append(
            dict(
                seed=positive["seed"],
                t=positive["T"],
                data=data,
                slot=positive["slot"] // 2,
                glove=positive["glove"],
                differ={k: item["variants"][k]["different"] for k in labels},
            )
        )
    write(ROOT / "r150/Trazas.json", cases)


if __name__ == "__main__":
    import sys

    if "--preparar" in sys.argv:
        prepare()
    panel()
