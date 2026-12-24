"""Panel estático y autónomo. Cada fila corresponde a las mismas tomas en los motores."""

import json
from pathlib import Path
from metricas484 import band, stats
from revision484 import revised
from fijo484 import fixed

HERE = Path(__file__).resolve().parent


def read(name):
    rows = list(map(json.loads, (HERE / f"{name}484.jsonl").read_text().splitlines()))
    for r in rows:
        r["fijo"] = fixed(r)
        if "484R" not in r:
            r["484R"] = revised(r)[0]
    return rows


def summarize(rows):
    target = [r for r in rows if band(r)]
    methods = {}
    for name in ("478R", "484", "484R", "460"):
        d = stats(target, name, "478R")
        s = stats(rows, name, "478R")
        methods[name] = dict(
            total=len(target),
            useful=d["useful"],
            hits=d["hit"],
            mild=d["eligible"],
            long=d["prolonged"],
            warnings=d["correctLong"],
            wrong=d["wrong"],
            miss=d["point"] - d["hit"],
            mae=d["mae"],
            points=d["point"],
            skipped=d["abstain"],
            early=d["early"],
            false=s["fp"],
            control=s["control"],
            earlyAll=s["early"],
            new=s["new_fp"],
            mistakes=s["new_wrong"],
            claims=s["claims"],
            positive=s["correctLong"],
        )
    return dict(
        methods=methods,
        tuned=stats(target, "fijo", "478R")["hit"],
        hands=len({r["seed"] for r in rows}),
        n=len(rows),
        handsBand=len({r["seed"] for r in target}),
    )


def build():
    a, b, c = map(read, ["Evaluacion", "Extra", "Repeticion"])
    out = []
    for group, rr in [
        ("Confirmaciones reunidas", b + c),
        ("Confirmación 1", b),
        ("Confirmación 2", c),
        ("Examen y réplica", a),
    ]:
        views = []
        for title, key, value in [
            ("Todos los videos", None, None),
            ("RGB conservado", "crf", 0),
            ("Compresión moderada", "crf", 18),
            ("Compresión fuerte", "crf", 28),
            ("Con guante", "glove", True),
            ("Sin guante", "glove", False),
            ("Cambio en otro dedo", "neighbor", True),
            ("Con movimiento", "motion", 1),
            ("Iluminación descendente", "light", "descenso"),
            ("Contraste bajo", "contrast", 1.1),
        ]:
            sub = [r for r in rr if key is None or r[key] == value]
            assert sub and any(band(r) for r in sub)
            views.append(dict(name=title, **summarize(sub)))
        out.append(dict(name=group, views=views))
    html = (
        (HERE / "panel484.template")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(out, ensure_ascii=False, allow_nan=False, separators=(",", ":")),
        )
    )
    (HERE / "Capilar484.html").write_text(html)


if __name__ == "__main__":
    build()
