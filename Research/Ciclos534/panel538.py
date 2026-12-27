import base64
from rutas538 import HERE
import json, csv

rows = json.loads((HERE / "Decisiones538.json").read_text())
with (HERE / "Comparacion538.csv").open("w") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "mano",
            "caso",
            "crf",
            "tiempo_disponible",
            "T90_programado",
            "532_corto",
            "538",
            "sensible",
            "red",
            "ajuste",
            "puntuacion",
        ]
    )
    for r in rows:
        for k, v in r["reads"].items():
            w.writerow(
                [
                    r["seed"],
                    r["case"],
                    r["crf"],
                    r["post"] if k == "corto" else k,
                    r["T"],
                    r["previous"] if k == "corto" else None,
                    v["538"],
                    v["sensible"],
                    v["red"],
                    v["exponencial"],
                    v["score"],
                ]
            )
out = (HERE / "plantilla538.html").read_text()
for k in ("Resultados", "Confirmacion"):
    out = out.replace("@@" + k + "@@", (HERE / (k + "538.json")).read_text())
for k in range(4):
    out = out.replace(
        f"@@F{k}@@",
        "data:image/png;base64,"
        + base64.b64encode((HERE / f"ejemplo/error{k}.png").read_bytes()).decode(),
    )
(HERE / "Capilar538.html").write_text(out)
