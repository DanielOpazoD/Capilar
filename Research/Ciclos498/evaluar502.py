"""Comparación emparejada. Construir las respuestas sin exponer etiquetas al lector."""

import argparse
from collections import Counter
import csv, json
import numpy as np
from evidencia495 import INPUT, META, prior, hashes
from incertidumbre495 import predict, load
from lector502 import verify
from rutas502 import WORK, HERE
from politica496 import decide as baseline
from politica502 import decide, OMIT
from metricas502 import TAGS, mark, report, target
from datos500 import feature

ARCHIVE = HERE / "Evaluacion502.jsonl"
SIGNALS = HERE / "Entradas502.npz"
METHODS = ("496", "502", *OMIT, "soloRetraso")


def label(p):
    return "" if p is None else ">=8" if p["side"] == 1 else round(p["t"], 6)


def blinded(r, n):
    q = prior({k: r[k] for k in INPUT})
    q["dual"] = r["dual"]
    q["risk"] = predict(q)
    baseline(q)
    q["neural"] = n
    return decide(q, True)


def compute(r, n):
    q = blinded(r, n)
    for k in ("tracked", "tissue", "risk", "489T", "496", "reason"):
        assert q[k] == r[k], k
    q.update({k: r[k] for k in META})
    return q


def records():
    import banco502

    banco502.verify_identity()
    assert hashes() == load()["hashes"]
    out = []
    signals = {}
    for tag in TAGS:
        items = json.loads((WORK / f"base{tag}.json").read_text())
        networks = json.loads((WORK / f"red{tag}.json").read_text())
        with np.load(WORK / f"signals{tag}.npz", allow_pickle=False) as f:
            signals[tag] = f["x"]
        batch = np.load(WORK / f"entrada{tag}.npy", allow_pickle=False)
        for r, n, x, mat, m in zip(
            items, networks, signals[tag], batch, banco502.read(tag), strict=True
        ):
            assert r["tag"] == tag and all(
                r[k] == m[k]
                for k in ("key", "seed", "sha", "pair", "start", "case", "T", "crf")
            )
            assert np.array_equal(feature(r, x), mat)
            out.append(compute(r, n))
    np.savez_compressed(SIGNALS, **signals)
    return out


def check(rows):
    assert len(rows) == len({r["key"] for r in rows}) == 576
    assert len({r["sha"] for r in rows}) == 573
    assert len({r["seed"] for r in rows}) == 64
    assert Counter(r["case"] for r in rows) == dict(llega=192, detenida=192, nula=192)
    assert Counter(r["tag"] for r in rows if target(r)) == dict(
        examen=36, replica=18, extra=18
    )
    assert len({r["seed"] for r in rows if target(r)}) == 24
    old = json.loads((HERE / "nube/matrices.json").read_text())["seeds"]
    ids = set(old["entrena"] + old["verifica"] + load()["fit"] + load()["calibrate"])
    seen = {}
    for r in rows:
        assert r["seed"] >= 31050001 and r["seed"] not in ids
        assert r == compute(r, r["neural"])
        signature = [label(r[k]) for k in METHODS]
        assert seen.setdefault(r["sha"], signature) == signature
        p, q = r["496"], r["502"]
        assert not p or q
        if q:
            assert r["origin"] is not None and q["at"] <= r["origin"] + 9.90001
            assert (q["side"] == 1 and q["t"] is None) or (
                q["side"] == -1 and 0 < q["t"] < 8
            )
        if p != q:
            assert r["tracked"] and abs(q["at"] - r["origin"] - 9.9) < 1e-6
            if not p:
                assert q["side"] == 1


def replay(rows):
    """Reconstruir las dos salidas neuronales y verificar cada decisión por lote."""
    import torch, inferir493, inferir500

    torch.set_num_threads(1)
    peak = 0.0
    with np.load(SIGNALS, allow_pickle=False) as f:
        for tag in TAGS:
            sub = [r for r in rows if r["tag"] == tag]
            batch = f[tag]
            dual = inferir493.predict(batch)
            for r, d in zip(sub, dual, strict=True):
                for key in ("point", "event", "late"):
                    peak = max(peak, abs(d[key] - r["dual"][key]))
            temp = [dict(r, dual=d) for r, d in zip(sub, dual, strict=True)]
            arr = np.stack([feature(r, x) for r, x in zip(temp, batch, strict=True)])
            for old, t, n in zip(sub, temp, inferir500.predict(arr), strict=True):
                for key in inferir500.FIELDS:
                    peak = max(peak, abs(n[key] - old["neural"][key]))
                q = blinded(t, n)
                assert q["reason502"] == old["reason502"]
                for k in METHODS:
                    a, b = q[k], old[k]
                    assert bool(a) == bool(b)
                    if a:
                        assert a["side"] == b["side"]
                        peak = max(peak, abs((a["t"] or 0) - (b["t"] or 0)))
    assert peak < 1e-4
    print("Máxima discrepancia de red o decisión", peak)


def export(rows):
    fields = "tag seed key sha crf glove neighbor motion light contrast family case limit T tracked".split()
    cols = "fp wrong hit correctLong useful error".split()
    with (HERE / "Comparacion502.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                *fields,
                *[a + k for k in ("496", "502") for a in ["T", *cols]],
                "motivo496",
                "motivo502",
                "motivo498",
                "deficit8",
                "ruido",
                "evento500",
                "tardio500",
                "decisionDesdeRetirada",
                *METHODS[2:],
            ]
        )
        for r in rows:
            out = [r[k] for k in fields]
            for k in ("496", "502"):
                v = mark(r, r[k])
                out.extend(
                    [
                        label(r[k]),
                        *[v[m] if m != "error" or v["point"] else "" for m in cols],
                    ]
                )
            z = r["residual"]
            w.writerow(
                [
                    *out,
                    r["reason"],
                    r["reason502"],
                    z["reason"],
                    z.get("deficit"),
                    z.get("noise"),
                    r["neural"]["event"],
                    r["neural"]["late"],
                    r["502"]["at"] - r["origin"] if r["502"] else "",
                    *[label(r[k]) for k in METHODS[2:]],
                ]
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--recalcular", action="store_true")
    parser.add_argument("--red", action="store_true")
    a = parser.parse_args()
    verify(archive=a.recalcular)
    rows = (
        list(map(json.loads, ARCHIVE.read_text().splitlines()))
        if a.recalcular
        else records()
    )
    check(rows)
    if a.red:
        replay(rows)
    if not a.recalcular:
        ARCHIVE.write_text(
            "".join(
                json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n" for r in rows
            )
        )
    export(rows)
    report(rows, METHODS)
