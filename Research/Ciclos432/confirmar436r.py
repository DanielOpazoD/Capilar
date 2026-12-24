"""Prueba secundaria con otras 48 manos. No modifica el informe del ensayo inicial."""

import csv
import json
import sys
from hashlib import sha256

from metricas436 import HERE, REFS, bootstrap, compare, gate, mark, tally
from politica436r import decide

SEAL = HERE / "Sello436R.json"
TABLE = HERE / "Confirmacion436R.csv"
METHODS = (*REFS, "primario", "final")


def manifest():
    return {
        k: sha256((HERE / k).read_bytes()).hexdigest()
        for k in (
            "Sello436.json",
            "confirmar436r.py",
            "politica436r.py",
            "ajustar436r.py",
            "Ajuste436R.json",
            "banco436r.py",
            "simular436r.sh",
            "Plan436R.md",
            "metricas436.py",
        )
    }


def verify():
    if not __debug__ or json.loads(SEAL.read_text()) != manifest():
        raise ValueError("Sello de la réplica inválido")


def run(tag):
    from inferencia374 import batch

    from banco436r import inputs, profiles, read
    from evaluar436 import record
    from motor436 import neural

    x = inputs(tag)
    z = profiles(tag)
    for blocks in zip(read(tag), batch(x), *neural(z, x), strict=True):
        r = blocks[0]
        full, _, primary = record(*blocks)
        gpu, space, clock = blocks[-1]
        old = (
            {j: full["prev430_" + j] for j in ("t", "at", "side")}
            if full["prev430_side"]
            else None
        )
        args = [
            old,
            r["m"],
            blocks[-3]["conjunto"],
            gpu["conjunto"],
            space,
            clock,
            float(full["shared423"]),
            float(full["loss417"]),
        ]
        new, why = decide(*args)
        row = {
            k: full[k]
            for k in (
                "key",
                "sha",
                "seed",
                "start",
                "T",
                "case",
                "band",
                "crf",
                "tag",
                "family",
                "light",
                "glove",
                "valid",
            )
        }
        row["decision"] = why
        row["input"] = json.dumps(
            [
                old,
                {
                    k: r["m"][k]
                    for k in (
                        "valid",
                        "quality",
                        "clock",
                        "directa",
                        "forma",
                        "pareada",
                        "fisica",
                        "snr",
                        "d6",
                        "d8",
                        "end",
                        "slope",
                        "central",
                        "edge",
                        "advance",
                        "start",
                    )
                },
                {
                    k: args[2][k]
                    for k in (
                        "before",
                        "median",
                        "anchored",
                        "p8",
                        "gap8",
                        "gapEnd",
                        "slopeEnd",
                        "spread",
                        "weakEvent",
                    )
                },
                *args[3:],
            ],
            allow_nan=False,
        )
        for field in ("side", "t", "at"):
            for name in REFS:
                row[name + "_" + field] = full[name + "_" + field]
            for name, value in [("primario", primary), ("final", new)]:
                row[name + "_" + field] = value[field] if value else None
        yield row


def calculate():
    import torch

    from banco436r import GROUPS, verify_identity
    from lector436 import verify as check

    check()
    verify_identity()
    torch.set_num_threads(1)
    rows = []
    for tag in GROUPS:
        rows.extend(run(tag))
        print(tag, len(rows), flush=True)
    verify()
    assert len(rows) == 960
    with TABLE.open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def summarize(rows):
    slices = {"all": rows}
    for k, a, b in [
        ("fast", 0.01, 6),
        ("target", 6, 8),
        ("six", 6, 7),
        ("seven", 7, 8),
        ("late", 8, 9),
    ]:
        slices[k] = [r for r in rows if a <= float(r["T"] or 0) < b]
    out = {g: {k: tally(rr, k) for k in METHODS} for g, rr in slices.items()}
    out["changes"] = {
        g: {k: compare(rr, "final", k) for k in METHODS[:-1]}
        for g, rr in slices.items()
    }
    return out


def report():
    verify()
    with TABLE.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r["key"] for r in rows}) == 960
    with (HERE / "Evaluacion436.csv").open() as f:
        original = list(csv.DictReader(f))
    for k in ("sha", "seed", "key"):
        assert not {r[k] for r in original}.intersection(r[k] for r in rows)
    hashes = {}
    for r in rows:
        v, why = decide(*json.loads(r["input"]))
        assert why == r["decision"] and bool(v) == bool(r["final_side"])
        if v:
            assert int(r["final_side"]) == v["side"] and bool(r["final_t"]) == (
                v["t"] is not None
            )
            assert abs(float(r["final_at"]) - v["at"]) < 1e-6
            assert abs(float(r["final_t"] or 0) - (v["t"] or 0)) < 1e-6
        if r["sha"] in hashes:
            other = hashes[r["sha"]]
            assert r["final_side"] == other["final_side"]
            assert abs(float(r["final_t"] or 0) - float(other["final_t"] or 0)) < 1e-4
        hashes[r["sha"]] = r
        r["stats"] = {k: mark(r, k) for k in METHODS}
    d = {
        tag: summarize([r for r in rows if r["tag"] == tag])
        for tag in ("examen", "replica")
    }
    d["both"] = summarize(rows)
    d["unique"] = len(hashes)
    d["gate"] = gate(d)
    d["vs430"] = bootstrap(rows, "prev430")
    d["vs436"] = bootstrap(rows, "primario")
    (HERE / "Resultados436R.json").write_text(
        json.dumps(d, indent=1, allow_nan=False) + "\n"
    )
    print(
        "Aciertos lentos",
        [
            (k, d["both"]["target"][k]["joint"])
            for k in ("prev430", "primario", "final")
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--sellar"]:
        with SEAL.open("x") as f:
            f.write(json.dumps(manifest(), indent=1) + "\n")
    elif sys.argv[1:] == ["--evaluar"]:
        verify()
        calculate()
        report()
    elif not sys.argv[1:]:
        report()
    else:
        raise SystemExit("Opción inválida")
