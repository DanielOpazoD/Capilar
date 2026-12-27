"""Evaluación secundaria con separación explícita de los 32 casos ya observados."""

import json
from hashlib import sha256
import csv
from rutas490 import HERE
from lector490 import SEAL, manifest
from evaluar490 import ARCHIVE, label
from revision490 import revised
from especificidad490 import central
from metricas490 import split, compare, intervals, mark, PRIOR

MODELS = ("478R", "484R", "486", "489T", "490", "490R", "centro")


def verify_revision():
    if not __debug__ or json.loads(SEAL.read_text()) != manifest():
        raise ValueError("Sello 490 inválido")
    for s in ("SelloRevision490", "SelloControl490", "Sello486"):
        for row in (HERE / (s + ".sha256")).read_text().splitlines():
            digest, path = row.split()
            if sha256((HERE / path).read_bytes()).hexdigest() != digest:
                raise ValueError("Contenido alterado en " + path)


def build(rows):
    for r in rows:
        r["490R"], r["reasonR"] = revised(r)
        r["centro"] = central(r)
        p = r["478R"]
        a = mark(r, p)
        for name in ["490R", "centro"]:
            q = r[name]
            b = mark(r, q)
            assert bool(p) == bool(q)
            if p:
                assert (p["side"], p["at"]) == (q["side"], q["at"])
                if p["side"] == -1:
                    assert 0 < q["t"] < 8 and abs(p["t"] - q["t"]) <= 0.600001
            assert all(
                a[i] == b[i] for i in ("fp", "wrong", "point", "emitted", "correctLong")
            )
    return rows


def results(rows):
    subs = split(rows)
    groups = {k: {name: compare(v, name) for name in MODELS} for k, v in subs.items()}
    band, other = groups["banda"], groups["fuera"]
    safety = {k: compare(rows, "490R", k) for k in PRIOR}
    alt = band["490R"]

    def better(ref):
        b = band[ref]
        return dict(
            precision=bool(
                alt["mae"] is not None
                and b["mae"] is not None
                and alt["mae"] < b["mae"]
            ),
            hits=alt["hit"] > b["hit"] if ref == "478R" else alt["hit"] >= b["hit"],
            outside=other["490R"]["hit"] >= other[ref]["hit"],
            safety=not (safety["478R"]["new_fp"] or safety["478R"]["new_wrong"]),
        )

    return dict(
        groups=groups,
        safety=safety,
        criteria={ref: better(ref) for ref in ("478R", "486")},
        intervals={
            ref: {
                k: intervals(subs[k], "490R", ref) for k in ("total", "banda", "fuera")
            }
            for ref in ("478R", "486", "centro")
        },
    )


def save(rows):
    assert len(rows) == 864
    with (HERE / "Revision490.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "serie",
                "confirmacion490R",
                "mano",
                "archivo",
                "caso",
                "crf",
                "T",
                "motivo",
            ]
            + [k + q for q in MODELS for k in ["T", "fp", "lado", "error", "util"]]
        )
        for r in rows:
            v = []
            for k in MODELS:
                a = mark(r, r[k])
                v.extend(
                    [
                        label(r[k]),
                        a["fp"],
                        a["wrong"],
                        a["error"] if a["point"] else "",
                        a["useful"],
                    ]
                )
            w.writerow(
                [
                    r["tag"],
                    int(r["tag"] != "examen"),
                    r["seed"],
                    r["key"],
                    r["case"],
                    r["crf"],
                    r["T"],
                    r["reasonR"],
                    *v,
                ]
            )
    report = {}
    for tag in ["examen", "replica", "extra", "confirmacion"]:
        sub = [
            r
            for r in rows
            if r["tag"] == tag or (tag == "confirmacion" and r["tag"] != "examen")
        ]
        assert len(sub) == (576 if tag == "confirmacion" else 288)
        d = report[tag] = results(sub)
        for part in ["banda", "fuera", "total"]:
            print(
                tag,
                part,
                [
                    (
                        k,
                        m["point"],
                        m["hit"],
                        round(m["mae"] or 0, 3),
                        m["correctLong"],
                        m["useful"],
                        m["fp"],
                        m["wrong"],
                    )
                    for k, m in d["groups"][part].items()
                ],
            )
    (HERE / "Revision490.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    verify_revision()
    save(build(list(map(json.loads, ARCHIVE.read_text().splitlines()))))
