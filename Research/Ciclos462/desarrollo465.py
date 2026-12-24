"""Comparación previa a la apertura de las dos particiones reservadas."""

import json
import numpy as np
from datos464 import HERE, WORK
from curva465 import fit
from politica465 import reader
from metricas460 import compare


def main():
    rows = json.loads((WORK / "dev.json").read_text())
    assert len(rows) == 288 and all(r["tag"] in ("desarrollo", "extra") for r in rows)
    assert len({r["seed"] for r in rows}) == 32
    d = {}
    for r in rows:
        r["466"], r["reason"] = reader(r)
        r["sinTiempo"] = reader(r, adjust=False)[0]
        r["sinRed"] = reader(r, network=False)[0]
        r["sinCentro"] = reader(r, center=False)[0]
        r["sinReposo"] = reader(r, rest=False)[0]
        r["sinVeto"] = reader(r, protect=False)[0]
        r["sinApertura"] = reader(r, expand=False)[0]
    for name, group in [
        ("total", rows),
        ("lentos", [r for r in rows if r["T"] and 6 <= r["T"] < 8]),
        ("nuevo", [r for r in rows if r["bank"] == "466"]),
    ]:
        d[name] = {
            m: compare(group, m, "460")
            for m in (
                "448",
                "454",
                "460",
                "460R",
                "466",
                "sinRed",
                "sinTiempo",
                "sinCentro",
                "sinReposo",
                "sinVeto",
                "sinApertura",
            )
        }
        for k, v in d[name].items():
            print(
                name,
                k,
                v["point"],
                v["hit"],
                round(v["mae"] or 0, 4),
                v["fp"],
                v["wrong"],
                v["new_wrong"],
            )
    d["forms"] = {}
    for c in (0, 18, 28):
        errors = []
        for r in rows:
            rest = r["center"]["rest"]
            if not (r["crf"] == c and r["T"] and (rest["score"] or 0) > 0.6):
                continue
            z = fit(rest)
            if z["t"] is None:
                continue
            errors.append(
                [
                    abs(v - r["T"])
                    for v in [z["t"], r["gpu"]["point"], r["deep"]["point"]]
                ]
            )
        d["forms"][c] = dict(
            n=len(errors),
            mae=dict(zip(["fit", "458", "464"], np.mean(errors, 0).tolist())),
        )
    (HERE / "Desarrollo465.json").write_text(
        json.dumps(d, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
