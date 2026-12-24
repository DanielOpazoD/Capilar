"""Selección exploratoria en históricos y ocho manos de desarrollo, sin acceso al examen."""

import json
from collections import Counter
from rutas514 import HERE, WORK
from politica514 import decide, OMIT
from metricas514 import measures, type_error, curves


def run():
    rr = json.loads((WORK / "pred512.json").read_text())
    assert (
        len(rr) == 9 * 360
        and len({r["seed"] for r in rr}) == 360
        and max(r["seed"] for r in rr) == 31057008
    )
    for r in rr:
        decide(r, True)
    parts = {
        "total": rr,
        "entrenamientoSeleccion": [r for r in rr if r["seed"] < 31049000],
        "posteriores": [r for r in rr if 31049000 <= r["seed"] < 31057000],
        "nuevas": [r for r in rr if r["seed"] >= 31057000],
    }
    result = {}
    for name, sub in parts.items():
        table = {k: measures(sub, k) for k in ("496", "502", "514", *OMIT)}
        result[name] = dict(
            table=table,
            curve=curves(sub),
            changed=dict(Counter(r["reason514"] for r in sub if r["496"] != r["514"])),
            errors=[
                dict(seed=r["seed"], crf=r["crf"], error=type_error(r, "514"))
                for r in sub
                if r["514"] != r["496"] and type_error(r, "514")
            ],
        )
        for k in ("496", "514"):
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
    (HERE / "Desarrollo514.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
