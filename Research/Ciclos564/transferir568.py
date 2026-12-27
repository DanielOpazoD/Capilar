"""Comparar las dos reglas congeladas, sin mezclar desarrollo y transferencia."""

import csv
import gzip
import json

from contraste568 import contrast
from lotes564 import HERE
from sondeo564 import simple, stress


def transfer():
    with gzip.open(HERE / "muestras/transfer.json.gz", "rt") as f:
        data = json.load(f)
    assert data["records"]["t2-68.json"] == data["records"]["t2-reflejo.json"]
    assert len(data["records"]) == len(data["manifest"]["cases"]) == 32
    for item in data["manifest"]["cases"]:
        yield item, data["records"][item["file"]]


def results(rows, path, rule):
    events = [e for e in rows if e["kind"] == "llega"]
    errors = [
        abs(e[path][rule] - e["t90"]) for e in events if e[path][rule] is not None
    ]
    controls = [e for e in rows if e["control"]]
    pending = [e for e in rows if e["pending"]]
    assert len(events) + len(controls) + len(pending) == len(rows)
    return dict(
        visibles=len(events),
        cifras=len(errors),
        aciertos=sum(int(e < 0.5) for e in errors),
        mae=sum(errors) / len(errors) if errors else None,
        controles=len(controls),
        falsos=sum(e[path][rule] is not None for e in controls),
        pendientes=len(pending),
        anticipaciones=sum(e[path][rule] is not None for e in pending),
        tiposDeFalsos=[e["file"] for e in controls if e[path][rule] is not None],
    )


def batch(captures):
    rows = []
    for item, doc in captures:
        a = contrast(doc, item["releaseUS"])
        rows.append(dict(item, **a))
    return dict(
        casos=rows,
        resumen={
            p: {k: results(rows, p, k) for k in ("original", "cifra")}
            for p in ("camara", "mov")
        },
    )


def run():
    report = {
        k: batch(f())
        for k, f in [
            ("inicial", simple),
            ("desarrollo", stress),
            ("transferencia", transfer),
        ]
    }
    (HERE / "Transferencia568.json").write_text(
        json.dumps(report, allow_nan=False, ensure_ascii=False, indent=2) + "\n"
    )
    with (HERE / "Camara568.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        fields = ["original", "cifra", "motivo", "fraccionCromatica", "retroceso"]
        w.writerow(["serie", "archivo", "tipo", "t90", "via", *fields])
        for name, q in report.items():
            print(name, q["resumen"])
            for r in q["casos"]:
                for p in ("camara", "mov"):
                    w.writerow(
                        [
                            name,
                            r["file"],
                            r["kind"],
                            r.get("t90"),
                            p,
                            *[r[p][k] for k in fields],
                        ]
                    )
    return report


if __name__ == "__main__":
    run()
