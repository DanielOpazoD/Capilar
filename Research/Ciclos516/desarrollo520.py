"""Selección exploratoria en históricos y ocho manos de desarrollo, sin acceso al examen."""

import json
from collections import Counter
from rutas520 import HERE, WORK
from politica520 import decide, OMIT
from metricas520 import measures, type_error, curves


def run():
    rr = json.loads((WORK / "pred517.json").read_text())
    assert (
        len(rr) == 9 * 416
        and len({r["seed"] for r in rr}) == 416
        and max(r["seed"] for r in rr) == 31064008
    )
    for r in rr:
        decide(r, True)
    parts = {
        "total": rr,
        "entrenamientoSeleccion": [r for r in rr if r["seed"] < 31049000],
        "posteriores": [r for r in rr if 31049000 <= r["seed"] < 31064000],
        "nuevas": [r for r in rr if r["seed"] >= 31064000],
    }
    result = {}
    for name, sub in parts.items():
        table = {k: measures(sub, k) for k in ("496", "514R", "514", "520", *OMIT)}
        result[name] = dict(
            table=table,
            curve=curves(sub),
            changed=dict(Counter(r["reason520"] for r in sub if r["496"] != r["520"])),
            errors=[
                dict(seed=r["seed"], crf=r["crf"], error=type_error(r, "520"))
                for r in sub
                if r["520"] != r["496"] and type_error(r, "520")
            ],
        )
        for k in ("496", "520"):
            d = table[k]
            print(
                name,
                k,
                *[
                    d[x]
                    for x in "anyPositive useful modified new_fp new_alarma new_corta new_fuera newMAE".split()
                ],
            )
        print(result[name]["changed"], result[name]["errors"][:8])
    (HERE / "Desarrollo520.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
