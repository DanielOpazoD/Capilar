"""Comprobación exploratoria, sin aplicar el veto de registro a los bancos antiguos."""

import json
from datos458 import WORK, HERE
from metricas460 import compare
from politica460 import reader


def run():
    rows = json.loads((WORK / "dev.json").read_text())
    forms = json.loads((WORK / "forma.json").read_text())
    assert len(rows) == 2520
    for r in rows:
        if r["bank"] != "460":
            r["shape"] = forms[r["key"]]
            r["track"] = None
        r["460"] = reader(r, tracking=r["bank"] == "460")[0]
    out = {}
    for name in ["todos", "436R", "442", "444", "460"]:
        for slow in [False, True]:
            group = [
                r
                for r in rows
                if (name == "todos" or r["bank"] == name)
                and (not slow or r["T"] and 6 <= r["T"] < 8)
            ]
            out[name + ("_lentos" if slow else "")] = {
                k: compare(group, k) for k in ["448", "460"]
            }
    (HERE / "Desarrollo460.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    for k, g in out.items():
        print(
            k,
            [
                (
                    v["point"],
                    v["hit"],
                    round(v["mae"] or 0, 4),
                    v["new_fp"],
                    v["new_wrong"],
                )
                for v in g.values()
            ],
        )


if __name__ == "__main__":
    run()
