"""Lector congelado, comparaciones emparejadas, incluyendo todos los controles."""

import csv, json
from collections import Counter
from datos476 import HERE
from combinar477 import run
from lector478 import verify
from metricas478 import ABLATIONS, PRIOR, mark, main
from politica478 import reader


def label(a):
    if not a:
        return ""
    return ">=8" if a["side"] == 1 else round(a["t"], 6)


def evaluate():
    from evaluar442 import worker_init
    import banco478

    worker_init()
    verify()
    banco478.verify_identity()
    rows = []
    seen = {}
    for tag in ("examen", "replica"):
        for r, m in zip(run(tag), banco478.read(tag), strict=True):
            assert all(
                r[k] == m[k]
                for k in ["sha", "key", "T", "start", "case", "seed", "crf", "pair"]
            )
            assert r["tag"] == tag
            r["478"], r["reason"] = reader(r)
            for name, flag in ABLATIONS.items():
                r[name] = reader(r, **{flag: False})[0]
            state = [label(r[k]) for k in (*PRIOR, "478")]
            assert seen.setdefault(r["sha"], state) == state
            rows.append(r)
    assert len(seen) == 430 and len(rows) == 432
    assert Counter(r["case"] for r in rows) == dict(llega=144, nula=144, detenida=144)
    assert sum((r["T"] or 0) >= 8 for r in rows) == 72
    (HERE / "Evaluacion478.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in rows)
    )
    fields = [
        "tag",
        "seed",
        "key",
        "crf",
        "case",
        "glove",
        "neighbor",
        "motion",
        "T",
        "limit",
        "origin",
        "start",
    ]
    with (HERE / "Evaluacion478.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            fields
            + [
                q + k
                for k in (*PRIOR, "478")
                for q in ["T", "FP", "Lado", "Prolongado", "Acierto", "Error"]
            ]
            + [
                "motivo",
                "contacto",
                "distancia",
                "T_oculto",
                "interrupcion",
                "cruce",
                "largo",
                "perdida",
            ]
        )
        for r in rows:
            line = [r[k] for k in fields]
            for k in (*PRIOR, "478"):
                a = mark(r, r[k])
                line.extend(
                    [
                        label(r[k]),
                        a["fp"],
                        a["wrong"],
                        a["correctLong"],
                        a["hit"],
                        a.get("error", ""),
                    ]
                )
            w.writerow(
                line
                + [
                    r["reason"],
                    r["contact"]["score"],
                    r["contact"]["distance"],
                    r["hidden"]["time"],
                    r["long"]["stop"],
                    r["long"]["event"],
                    r["long"]["late"],
                    r["long"]["loss"],
                ]
            )
    main(rows)


if __name__ == "__main__":
    evaluate()
