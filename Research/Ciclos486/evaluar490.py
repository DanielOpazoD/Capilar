"""Comparación con registro de identidad por vídeo y análisis repetible sin los MP4."""

import argparse
import csv
import json
from collections import Counter

from rutas490 import HERE, WORK
from lector490 import verify, manifest, SEAL
from correccion486 import versions
from politica490 import timing, reader
from metricas490 import ABLATIONS, PRIOR, TAGS, mark, report, band

METHODS = (*PRIOR, "486", "489T", "490")
ARCHIVE = HERE / "Evaluacion490.jsonl"


def apply(r):
    versions(r)
    r["489T"] = timing(r)
    r["490"], r["reason"] = reader(r)
    for key, flag in ABLATIONS.items():
        r[key] = reader(r, **{flag: False})[0]
    return r


def label(v):
    return "" if not v else (">=8" if v["side"] == 1 else round(v["t"], 6))


def records():
    import banco490

    verify()
    banco490.verify_identity()
    for tag in TAGS:
        data = json.loads((WORK / f"lector{tag}.json").read_text())
        for r, m in zip(data, banco490.read(tag), strict=True):
            assert r["tag"] == tag and all(
                r[k] == m[k]
                for k in ("sha", "key", "seed", "case", "crf", "T", "start", "pair")
            )
            yield apply(r)


def check(rows):
    if not __debug__ or manifest() != json.loads(SEAL.read_text()):
        raise ValueError("Sello inválido")
    assert len({r["key"] for r in rows}) == len(rows) == 864
    assert len({r["seed"] for r in rows}) == 96
    assert Counter((r["tag"], r["case"]) for r in rows) == {
        (t, c): 96 for t in TAGS for c in ("llega", "nula", "detenida")
    }
    assert Counter(r["T"] >= 8 for r in rows if band(r)) == {True: 108, False: 108}
    seen = {}
    for r in rows:
        again = apply(dict(r))
        assert r == again
        a = mark(r, r["478R"])
        for k in ("486", "489T"):
            b = mark(r, r[k])
            assert all(
                a[i] == b[i] for i in ("fp", "wrong", "point", "emitted", "correctLong")
            )
            if r[k]:
                assert (
                    r[k]["at"] == r["478R"]["at"] and r[k]["side"] == r["478R"]["side"]
                )
        state = [label(r[k]) for k in (*METHODS, *ABLATIONS)]
        assert seen.setdefault(r["sha"], state) == state
    assert len(seen) == 859


def export(rows):
    fields = "tag seed key sha crf glove neighbor motion light case T limit family contrast".split()
    measures = ["fp", "wrong", "correctLong", "point", "hit", "error", "useful"]
    with (HERE / "Comparacion490.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            fields
            + [q + k for k in METHODS for q in ["T", *measures]]
            + [
                "motivo",
                "registro",
                "rebote487",
                "reloj487",
                "reloj488",
                "deficit8",
                "margen",
                "evento489",
                "prolongado489",
                "antes489",
            ]
        )
        for r in rows:
            entries = []
            for k in METHODS:
                m = mark(r, r[k])
                entries.extend(
                    [label(r[k])]
                    + [m[q] if q != "error" or m["point"] else "" for q in measures]
                )
            z, l, c = r["stability"], r["local"], r["clock"]
            w.writerow(
                [r[k] for k in fields]
                + entries
                + [
                    r["reason"],
                    r["recenter"]["reason"],
                    z.get("veto"),
                    z.get("time"),
                    l.get("time"),
                    l.get("observed8"),
                    l.get("uncertainty"),
                    c["event"],
                    c["late"],
                    c["before"],
                ]
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--recalcular", action="store_true")
    opts = p.parse_args()
    rows = (
        list(map(json.loads, ARCHIVE.read_text().splitlines()))
        if opts.recalcular
        else list(records())
    )
    check(rows)
    if not opts.recalcular:
        ARCHIVE.write_text(
            "".join(
                json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n" for r in rows
            )
        )
    export(rows)
    report(rows)
