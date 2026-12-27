"""Comparación emparejada con los tres formatos en manos inéditas."""

import csv
import json
from collections import Counter
from combinar465 import run as scores
from datos464 import HERE
from lector466 import verify
from metricas466 import main, mark
from politica465 import reader


def show(v):
    if v is None:
        return ""
    return ">=8" if v["side"] == 1 else round(v["t"], 5)


def run():
    from evaluar442 import worker_init
    import banco466

    worker_init()
    verify()
    banco466.verify_identity()
    rows = []
    seen = {}
    for tag in ("examen", "replica"):
        src = banco466.read(tag)
        for r, a in zip(scores(tag), src, strict=True):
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
            r["466"], r["reason"] = reader(r)
            for name, flag in [
                ("sinCentro", "center"),
                ("sinReposo", "rest"),
                ("sinRed", "network"),
                ("sinVeto", "protect"),
                ("sinApertura", "expand"),
                ("sinTiempo", "adjust"),
            ]:
                r[name] = reader(r, **{flag: False})[0]
            decision = tuple(show(r[k]) for k in ("448", "454", "460", "460R", "466"))
            assert seen.setdefault(r["sha"], decision) == decision
            rows.append(r)
    assert (
        len(rows) == 432 and len(seen) == 432 and len({r["seed"] for r in rows}) == 48
    )
    assert Counter(r["case"] for r in rows) == dict(llega=144, nula=144, detenida=144)
    assert len({r["key"] for r in rows}) == 432
    (HERE / "Evaluacion466.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in rows)
    )
    with (HERE / "Evaluacion466.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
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
                "T460",
                "T460R",
                "T466",
                "motivo",
                "centro",
                "correccion_px",
                "reposo",
                "deficit_final",
                "ambiguedad",
                "distorsion",
                "FP448",
                "FP454",
                "FP460",
                "FP460R",
                "FP466",
                "lado448",
                "lado454",
                "lado460",
                "lado460R",
                "lado466",
                "error448",
                "error454",
                "error460",
                "error460R",
                "error466",
            ]
        )
        for r in rows:
            w.writerow(
                [r[k] for k in fields]
                + [show(r[m]) for m in ("376", "448", "454", "460", "460R", "466")]
                + [
                    r["reason"],
                    r["center"]["score"],
                    r["center"]["correction"],
                    r["center"]["rest"]["score"],
                    r["center"]["rest"]["end"],
                    r["deep"]["ambiguity"],
                    r["deep"]["error"],
                ]
                + [
                    mark(r, r[m]).get(k, 0 if k != "error" else "")
                    for k in ("fp", "wrong", "error")
                    for m in ("448", "454", "460", "460R", "466")
                ]
            )
    main(rows)


if __name__ == "__main__":
    run()
