"""Genera el panel local. Solo integra los ensayos sintéticos incluidos."""

import json
from datos452 import HERE


def generate():
    table = json.loads((HERE / "Resultados454.json").read_text())
    chart = json.loads((HERE / "Rampas450.json").read_text())
    groups = {
        k: {
            m: {
                col: table[k][m][col]
                for col in (
                    "eligible",
                    "point",
                    "hit",
                    "mae",
                    "fp",
                    "wrong",
                    "control",
                    "new_fp",
                    "new_wrong",
                )
            }
            for m in ("376", "448", "454")
        }
        for k in (
            p + s
            for p in ["total", "crf0", "crf18", "crf28"]
            for s in ["", "_lentos", "_seis", "_siete"]
        )
    }
    html = (HERE / "panel454.html.in").read_text()
    html = html.replace("VISOR450", (HERE / "visor450.html.in").read_text()).replace(
        "SCRIPT450", (HERE / "visor450.js").read_text()
    )
    (HERE / "Capilar454.html").write_text(
        html.replace("DATA454", json.dumps(groups)).replace(
            "DATA450", json.dumps(chart)
        )
    )


if __name__ == "__main__":
    generate()
