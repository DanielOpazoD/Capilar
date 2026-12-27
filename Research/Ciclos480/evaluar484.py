"""Aplicar el algoritmo fijado y comprobar identidad antes de puntuar por mano."""

import argparse, csv, json
from collections import Counter
from datos483 import HERE, WORK
from lector484 import verify
from metricas484 import PRIOR, ABLATIONS, mark, save
from politica484 import reader, conservative


def label(v):
    return "" if not v else (">=8" if v["side"] == 1 else round(v["t"], 6))


def apply(r):
    r["484"], r["reason"] = reader(r)
    r["484S"], r["safeReason"] = conservative(r)
    for k, v in ABLATIONS.items():
        r[k] = reader(r, **{v: False})[0]
    return r


def evaluate(extra=False):
    if extra:
        from extension484 import banco484

        tags = ("extra",)
    else:
        import banco484

        tags = ("examen", "replica")
    verify()
    banco484.verify_identity()
    rows = []
    seen = {}
    for tag in tags:
        features = json.loads((WORK / f"features{tag}.json").read_text())
        for r, m in zip(features, banco484.read(tag), strict=True):
            assert r["tag"] == tag and all(
                r[k] == m[k]
                for k in ("sha", "key", "seed", "case", "crf", "T", "start", "pair")
            )
            apply(r)
            state = [label(r[k]) for k in (*PRIOR, "484", "484S")]
            assert seen.setdefault(r["sha"], state) == state
            rows.append(r)
    assert len(seen) == (287 if extra else 573)
    assert Counter(r["case"] for r in rows) == {
        k: 96 * len(tags) for k in banco484.CASES
    }
    save_files(rows, extra)


def save_files(rows, extra):
    name = "Extra" if extra else "Evaluacion"
    (HERE / f"{name}484.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n" for r in rows)
    )
    fields = "tag seed key sha crf glove neighbor motion light case T limit family contrast".split()
    methods = (*PRIOR, "484", "484S")
    metrics = ["fp", "wrong", "correctLong", "point", "hit", "error", "useful"]
    prefix = "ComparacionExtra" if extra else "Comparacion"
    with (HERE / f"{prefix}484.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            fields
            + [q + k for k in methods for q in ["T", *metrics]]
            + [
                "motivo",
                "registro",
                "ajuste_px",
                "area_px",
                "contraste",
                "reloj482",
                "confianzaCruce",
                "confianzaLado",
                "dispersion_s",
            ]
        )
        for r in rows:
            entries = []
            for k in methods:
                a = mark(r, r[k])
                entries.extend(
                    [label(r[k])]
                    + [a[t] if t != "error" or a["point"] else "" for t in metrics]
                )
            b = r["boundary"]
            writer.writerow(
                [r[k] for k in fields]
                + entries
                + [
                    r["reason"],
                    r["recenter"]["reason"],
                    r["recenter"]["shift"],
                    r["trajectory"]["area"],
                    r["trajectory"]["blanch"],
                    r["occlusion"]["time"],
                    b["event"],
                    b["late"],
                    b["spread"],
                ]
            )
    return save(rows, "Confirmacion" if extra else "Resultados")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--extra", action="store_true")
    evaluate(parser.parse_args().extra)
