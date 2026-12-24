"""Verificación independiente de identidad de archivo y comparación de decisiones."""

import argparse
import csv
import json
from collections import Counter
from rutas496 import WORK, HERE
from lector496 import verify
from metricas496 import TAGS, BASE, OMIT, mark, report, band
from evidencia495 import INPUT, META, hashes, prior
from incertidumbre495 import predict, load
from politica496 import decide

ARCHIVE = HERE / "Evaluacion496.jsonl"
METHODS = (*BASE, "496T", "496")


def label(d):
    return "" if not d else ">=8" if d["side"] == 1 else round(d["t"], 6)


def compute(r):
    # Ni la etiqueta, ni la compresión, ni el resto de la mano pasan a la política.
    q = prior({k: r[k] for k in INPUT})
    q["dual"] = r["dual"]
    q["risk"] = predict(q)
    for k in ("windows", "tissue", "490", "489T", "risk", "tracked"):
        assert q[k] == r[k], k
    decide(q)
    for key, flag in OMIT.items():
        q[key] = decide(dict(q), **{flag: False})["496"]
    q.update({k: r[k] for k in META})
    return q


def records():
    import banco496

    banco496.verify_identity()
    for tag in TAGS:
        obs = json.loads((WORK / f"evidencia{tag}.json").read_text())
        assert obs["hashes"] == hashes() == load()["hashes"]
        for r, m in zip(obs["rows"], banco496.read(tag), strict=True):
            assert r["tag"] == tag and all(
                r[k] == m[k]
                for k in ("seed", "sha", "key", "start", "T", "case", "pair", "crf")
            )
            yield compute(r)


def check(rows):
    assert len(rows) == len({r["key"] for r in rows}) == 864
    assert len({r["seed"] for r in rows}) == 96
    assert Counter(r["case"] for r in rows) == dict(llega=288, detenida=288, nula=288)
    assert Counter(r["tag"] for r in rows if band(r)) == dict(
        examen=72, replica=24, extra=48
    )
    assert Counter(r["T"] >= 8 for r in rows if band(r)) == {False: 72, True: 72}
    assert len({r["sha"] for r in rows}) == 860
    old = set(load()["fit"]) | set(load()["calibrate"])
    seen = {}
    for r in rows:
        assert r["seed"] >= 31046001 and r["seed"] not in old
        assert compute(r) == r
        signature = [label(r[k]) for k in (*METHODS, *OMIT)]
        assert seen.setdefault(r["sha"], signature) == signature
        a, b = r["489T"], r["496T"]
        assert bool(a) == bool(b) and (
            not a or (a["side"], a["at"]) == (b["side"], b["at"])
        )
        for k in METHODS:
            q = r[k]
            if q and k == "496":
                assert r["origin"] is not None and q["at"] <= r["origin"] + 9.90001
                assert (q["side"] == 1 and q["t"] is None) or (
                    q["side"] == -1 and 0 < q["t"] < 8
                )


def export(rows):
    tags = "tag seed key sha crf glove neighbor motion light contrast family case limit T".split()
    measures = "fp wrong hit correctLong error useful".split()
    with (HERE / "Comparacion496.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                *tags,
                *[v + k for k in METHODS for v in ["T", *measures]],
                "motivo",
                "candidato492",
                "demora492",
                "confirmacion492",
                "cuadro492",
                "Ttejido",
                "ladoTejido",
                "apoyoCruce",
                "apoyoTardio",
                "opciones",
                "limiteInferior",
                "limiteSuperior",
                "decisionDesdeRetirada",
            ]
        )
        for r in rows:
            fields = []
            for k in METHODS:
                a = mark(r, r[k])
                fields.extend(
                    [
                        label(r[k]),
                        *[a[m] if m != "error" or a["point"] else "" for m in measures],
                    ]
                )
            z, l, d = r["windows"], r["tissue"], r["risk"]
            w.writerow(
                [
                    *[r[k] for k in tags],
                    *fields,
                    r["reason"],
                    z["candidate"],
                    z["delay"],
                    z["confirmedAt"],
                    z["firstFrameAt"],
                    l["time"],
                    l.get("side8"),
                    d["event"],
                    d["late"],
                    "|".join(d["options"]),
                    d["low"],
                    d["high"],
                    r["496"]["at"] - r["origin"] if r["496"] else "",
                ]
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--recalcular", action="store_true")
    args = p.parse_args()
    verify(args.recalcular)
    rows = (
        list(map(json.loads, ARCHIVE.read_text().splitlines()))
        if args.recalcular
        else list(records())
    )
    check(rows)
    if not args.recalcular:
        ARCHIVE.write_text(
            "".join(
                json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n" for r in rows
            )
        )
    export(rows)
    report(rows)
