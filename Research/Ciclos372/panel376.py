"""Análisis interactivo local sin dependencias externas en el navegador."""

import json
from metricas376 import HERE, load


def main():
    curves = json.loads((HERE / "Curvas376.json").read_text())
    items = []
    for r in load("Evaluacion376.csv"):
        keys = "key seed tag case light T limit valid decision reason origin start final_t final_side revisada_t revisada_side joint low8 upper".split()
        v = {k: r[k] for k in keys}
        for k in ("final", "revisada"):
            v[k] = {
                f: r["stats"][k].get(f, 0)
                for f in ("joint", "fp", "under", "over", "long", "useful")
            }
        v["series"] = (
            {
                k: [round(100 * (1 - x), 4) for x in arr]
                for k, arr in curves[r["key"]].items()
            }
            if int(r["valid"])
            else None
        )
        items.append(v)
    data = json.loads((HERE / "Resultados376.json").read_text())
    u = json.dumps(
        dict(items=items, **data),
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    (HERE / "Capilar376.html").write_text(
        (HERE / "informe.html.in").read_text().replace("__REPORT__", u)
    )


if __name__ == "__main__":
    main()
