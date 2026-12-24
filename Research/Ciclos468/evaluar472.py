"""Comparación emparejada con los tres formatos en manos inéditas."""

import csv
import json
from collections import Counter
from combinar471 import run as scores
from datos470 import HERE
from lector472 import verify
from metricas472 import main, mark
from politica472 import reader


def show(v):
    if v is None:
        return ""
    return ">=8" if v["side"] == 1 else round(v["t"], 5)


def run():
    from evaluar442 import worker_init
    import banco472

    worker_init()
    verify()
    banco472.verify_identity()
    rows = []
    seen = {}
    for tag in ("examen", "replica"):
        src = banco472.read(tag)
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
            r["472"], r["reason"] = reader(r)
            for name, flag in [
                ("sinRelojes", "regional"),
                ("sinRed", "network"),
                ("sinFrontera", "boundary"),
                ("sinApertura", "expand"),
                ("sinTiempo", "adjust"),
            ]:
                r[name] = reader(r, **{flag: False})[0]
            decision = tuple(
                show(r[k]) for k in ("448", "454", "460", "460R", "466", "466S", "472")
            )
            assert seen.setdefault(r["sha"], decision) == decision
            rows.append(r)
    assert (
        len(rows) == 432 and len(seen) == 431 and len({r["seed"] for r in rows}) == 48
    )
    assert Counter(r["case"] for r in rows) == dict(llega=144, nula=144, detenida=144)
    assert len({r["key"] for r in rows}) == 432
    (HERE / "Evaluacion472.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in rows)
    )
    with (HERE / "Evaluacion472.csv").open("w") as f:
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
        methods = ("448", "454", "460", "466", "466S", "472")
        w.writerow(
            fields
            + ["T" + k for k in methods]
            + [
                "motivo",
                "superficie",
                "area_px",
                "reloj_regional",
                "acuerdo",
                "prob_cruce",
                "prob_largo",
            ]
            + [a + m for a in ("FP", "lado", "error") for m in methods]
        )
        for r in rows:
            w.writerow(
                [r[k] for k in fields]
                + [show(r[m]) for m in methods]
                + [
                    r["reason"],
                    r["surface"]["score"],
                    r["surface"]["area"],
                    r["regional"]["time"],
                    r["regional"]["score"],
                    r["spatial"]["event"],
                    r["spatial"]["late"],
                ]
                + [
                    mark(r, r[m]).get(k, 0 if k != "error" else "")
                    for k in ("fp", "wrong", "error")
                    for m in methods
                ]
            )
    main(rows)


if __name__ == "__main__":
    run()
