"""Examinar diferencias entre parejas y aceptación en un solo video tras la prueba."""

import csv
import json
from collections import Counter

from metricas430 import HERE, read


def analyze(rows, pairs):
    by_key = {r["key"]: r for r in rows}
    assert len(by_key) == 960 and len(pairs) == 384
    for p in pairs:
        a, b = by_key[p["key"]], by_key[p["control"]]
        assert a["case"] == "llega" and b["case"] == "detenida"
        assert all(a[k] == b[k] for k in ("seed", "family", "crf", "light", "motion"))
        signal = p["afterT90"]
        out = dict(
            key=a["key"],
            control=b["key"],
            seed=a["seed"],
            T=a["T"],
            limit=b["limit"],
            crf=a["crf"],
            sameThroughT90=p["sameThroughT90"],
            sameThroughWindow=p["sameThroughWindow"],
            **signal,
        )
        for k in ("anterior", "prev418", "prev424", "final"):
            t, c = (r["stats"][k] for r in (a, b))
            out[k + "_util"] = t.get("useful", 0)
            out[k + "_fp"] = c.get("fp", 0)
            out[k + "_ambos"] = int(bool(t) and bool(c))
            out[k + "_cifra"] = a[k + "_t"]
            out[k + "_control"] = b[k + "_t"]
        for k in (
            "event424",
            "conjunto_event",
            "conjunto_zoneVote",
            "cross429",
            "shared423",
        ):
            out[k + "_margen"] = float(a[k]) - float(b[k]) if a[k] and b[k] else None
        yield out


def main():
    rr = read()
    pairs = json.loads((HERE / "Pixeles430b.json").read_text())["pairs"]
    records = list(analyze(rr, pairs))
    with (HERE / "Pares430.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)
    print(
        "Controles",
        Counter(
            (r["case"], r["limit"], r["crf"])
            for r in rr
            if r["stats"]["final"].get("fp")
        ),
    )
    for label, group in [
        ("todo", records),
        ("sin diferencia en ventana", [r for r in records if r["frames"] == 0]),
        ("alarmas", [r for r in records if r["final_fp"]]),
        ("entre 7,8 y 8,2", [r for r in records if 7.8 <= float(r["T"]) <= 8.2]),
    ]:
        print(
            label,
            len(group),
            {
                k: sum(r[k] for r in group)
                for k in [
                    "prev424_util",
                    "final_util",
                    "prev424_fp",
                    "final_fp",
                    "final_ambos",
                ]
            },
            sum((r["conjunto_event_margen"] or 0) > 1e-5 for r in group),
        )


if __name__ == "__main__":
    main()
