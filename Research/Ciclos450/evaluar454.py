"""Comparación emparejada con los tres formatos en manos inéditas."""

import csv
import json
from collections import Counter
from combinar453 import scores
from datos452 import HERE
from lector454 import verify
from metricas454 import main, mark
from politica453 import reader


def show(v):
    if v is None:
        return ""
    return ">=8" if v["side"] == 1 else round(v["t"], 5)


def run():
    from evaluar442 import worker_init
    import banco454

    worker_init()
    verify()
    banco454.verify_identity()
    rows = []
    seen = {}
    for tag in ("examen", "replica"):
        src = banco454.read(tag)
        for r, a in zip(scores("454", tag), src, strict=True):
            assert all(
                r[k] == a[k]
                for k in (
                    "key",
                    "sha",
                    "T",
                    "pair",
                    "crf",
                    "neighbor",
                    "seed",
                    "start",
                    "case",
                )
            )
            r["tag"] = tag
            r["376"] = (
                {k: r["anterior_" + k] for k in ("t", "at", "side")}
                if r["anterior_side"]
                else None
            )
            r["454"], r["reason"] = reader(r)
            r["soloTiempo"] = reader(r, expand=False, veto=False)[0]
            r["sinVeto"] = reader(r, veto=False)[0]
            r["sinAmpliar"] = reader(r, expand=False)[0]
            decision = tuple(show(r[k]) for k in ("448", "454"))
            assert seen.setdefault(r["sha"], decision) == decision
            rows.append(r)
    assert (
        len(rows) == 432 and len(seen) == 429 and len({r["seed"] for r in rows}) == 48
    )
    assert Counter(r["case"] for r in rows) == dict(llega=144, nula=144, detenida=144)
    assert len({r["key"] for r in rows}) == 432
    (HERE / "Evaluacion454.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in rows)
    )
    with (HERE / "Evaluacion454.csv").open("w") as f:
        w = csv.writer(f)
        fields = [
            "key",
            "tag",
            "seed",
            "pair",
            "crf",
            "glove",
            "neighbor",
            "case",
            "limit",
            "T",
            "start",
            "origin",
            "opt",
        ]
        w.writerow(
            fields
            + [
                "T376",
                "T448",
                "T454",
                "motivo",
                "FP448",
                "FP454",
                "lado448",
                "lado454",
                "error448",
                "error454",
            ]
        )
        for r in rows:
            w.writerow(
                [r[k] for k in fields]
                + [show(r[m]) for m in ("376", "448", "454")]
                + [r["reason"]]
                + [
                    mark(r, r[m]).get(k, 0 if k != "error" else "")
                    for k in ("fp", "wrong", "error")
                    for m in ("448", "454")
                ]
            )
    main(rows)


if __name__ == "__main__":
    run()
