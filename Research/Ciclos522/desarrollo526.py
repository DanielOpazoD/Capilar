import json
from rutas526 import WORK, HERE
from politica526 import decide, OMIT
from metricas526 import measures, type_error


def main():
    rows = json.loads((WORK / "dev.json").read_text())
    assert (
        len(rows) == 1872
        and len(set(r["seed"] for r in rows)) == 208
        and all(31049000 < r["seed"] < 31068000 for r in rows)
    )
    for r in rows:
        decide(r, True)
    table = {k: measures(rows, k) for k in ("496", "526", *OMIT)}
    for k, d in table.items():
        print(
            k,
            *[
                d[i]
                for i in "anyPositive useful new_fp new_alarma new_corta new_fuera".split()
            ],
        )
    changes = [
        dict(
            hand=r["seed"],
            crf=r["crf"],
            truth=r["T"],
            error=type_error(r, "526"),
            out=r["526"],
        )
        for r in rows
        if r["526"] != r["496"]
    ]
    print([(a["hand"], a["crf"], a["truth"], a["error"]) for a in changes])
    (HERE / "Desarrollo526.json").write_text(
        json.dumps(dict(table=table, changes=changes), indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
