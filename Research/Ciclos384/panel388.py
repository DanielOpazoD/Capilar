"""Análisis interactivo local sin dependencias externas en el navegador."""

import json

from metricas388 import HERE, load
from pares388 import slot


def main():
    curves = json.loads((HERE / "Curvas388.json").read_text())
    items = []
    for r in load("Evaluacion388.csv"):
        keys = [
            "key",
            "seed",
            "tag",
            "case",
            "light",
            "T",
            "limit",
            "valid",
            "decision",
            "reason",
            "origin",
            "start",
            "final_t",
            "final_side",
            "previa_t",
            "previa_side",
            "conjunto_double",
            "conjunto_utility",
            "anterior_t",
            "anterior_side",
            "joint",
            "low8",
            "upper",
            "conjunto_low",
            "conjunto_high",
            "conjunto_stop",
            "conjunto_event",
        ]
        v = {k: r[k] for k in keys}
        for k in ("final", "anterior"):
            v[k] = {
                f: r["stats"][k].get(f, 0)
                for f in ("joint", "fp", "under", "over", "long", "useful")
            }
        v["group"] = [r["seed"], slot(r) if r["tag"] != "estres" else None]
        v["sha"] = r["sha"]
        v["inherited"] = [
            k
            for k in ("base", "principal", "revisada", "anterior", "previa")
            if any(
                r["stats"]["final"].get(f) and not r["stats"][k].get(f)
                for f in ("fp", "over", "under")
            )
        ]
        v["series"] = (
            {
                k: [round(100 * (1 - x), 4) for x in arr]
                for k, arr in curves[r["key"]].items()
                if k != "density"
            }
            if int(r["valid"])
            else None
        )
        v["density"] = curves[r["key"]]["density"] if v["series"] else None
        items.append(v)
    data = json.loads((HERE / "Resultados388.json").read_text())
    camera = json.loads((HERE / "Camara386.json").read_text())
    data["camera"] = {k: camera[k] for k in ("drift", "witness", "profiles")}
    data["codec"] = [
        {k: r[k] for k in ("seed", "target", "limit", "changed")}
        for r in json.loads((HERE / "Restauracion385.json").read_text())["rows"]
    ]
    data["info"] = json.loads((HERE / "Informacion388.json").read_text())
    data["paired"] = json.loads((HERE / "Pares388.json").read_text())
    u = json.dumps(
        dict(items=items, **data),
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    (HERE / "Capilar388.html").write_text(
        (HERE / "informe.html.in").read_text().replace("__REPORT__", u)
    )


if __name__ == "__main__":
    main()
