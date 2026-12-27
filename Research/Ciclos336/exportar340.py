"""Unir etiquetas solo después de la lectura. CSV sintético, sin archivos reales."""

import csv
import json
from shutil import copyfile

from paridad339 import compare
from simulador338 import ROOT, B


def read(name):
    return json.loads((B / (name + ".json")).read_text())


def export():
    from base339 import verify

    verify()
    rows = read("manifiesto")
    models = {r["key"]: r for r in read("predicciones")}
    screen = {r["key"]: r for r in read("pantalla")}
    assert len(models) == len(rows) == 850 and set(screen) == {
        r["key"] for r in rows if r["camera"] != "rgb"
    }
    table = []
    for m in rows:
        p = models[m["key"]]
        s = screen.get(m["key"], {})
        row = {
            k: m[k]
            for k in (
                "seed",
                "key",
                "band",
                "T",
                "family",
                "camera",
                "contrast",
                "limit",
                "start",
                "opticalT",
                "opticalAmplitude",
                "arm",
                "law",
                "glove",
                "crf",
                "sha",
                "raw",
                "feed",
            )
        }
        if m["camera"] == "rgb":
            row["crf"] = 0
        row.update(
            {k: p[k] for k in ("registered", "geom", "side334", "side334R", "route")}
        )
        for model in ("244", "310", "316", "334", "334R"):
            ev = p[model] or {}
            for k in ("t90", "at", "onset", "lo", "hi"):
                row[model + "_" + k] = ev.get(k)
        row["screen"] = s.get("screen", "rechazo" if s else None)
        for k in ("estimate", "lo", "hi", "result", "detail"):
            row["app_" + k] = s.get(k)
        table.append(row)
    checked = compare()
    (ROOT / "Paridad339.json").write_text(json.dumps(checked, indent=2) + "\n")
    copyfile(B / "Gemelos338.csv", ROOT / "Gemelos338.csv")
    with (ROOT / "Tomas340.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(table)


if __name__ == "__main__":
    export()
