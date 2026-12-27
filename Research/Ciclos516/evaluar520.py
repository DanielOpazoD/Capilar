"""Examen tras fijar el lector. La decisión recibe solo características de una toma."""

from collections import Counter
import json, csv, argparse
import numpy as np
from visibilidad512 import assess
from rutas520 import WORK, HERE
from lector520 import verify
from metricas520 import report, target, type_error
from metricas490 import TAGS
from evaluar502 import label
from evidencia495 import INPUT, META, prior, hashes
from incertidumbre495 import predict, load
from politica496 import decide as original
from politica502 import decide as previous
from zonas516 import predict as zone
from politica520 import decide, OMIT

ARCHIVE = HERE / "Evaluacion520.jsonl"
SIGNALS = HERE / "Entradas520.npz"
METHODS = ("496", "514R", "520", "514", *OMIT)


def blinded(r, n, s):
    q = prior({k: r[k] for k in INPUT})
    q["dual"] = r["dual"]
    q["risk"] = predict(q)
    original(q)
    q["neural"] = n
    previous(q)
    q["visible"] = r["visible"]
    q["seq"] = s
    q.update(geo=r["geo"], zones=r["zones"])
    return decide(q, True)


def compute(r, n, s):
    q = blinded(r, n, s)
    assert all(
        r[k] == q[k] for k in ("496", "tracked", "risk", "489T", "windows", "tissue")
    )
    q.update({k: r[k] for k in META})
    return q


def records():
    import banco520
    from datos500 import feature

    banco520.verify_identity()
    assert hashes() == load()["hashes"]
    out = []
    signals = {}
    for tag in TAGS:
        base, net, seq, geo = [
            json.loads((WORK / f"{t}{tag}.json").read_text())
            for t in ("base", "red", "secuencia", "geo")
        ]
        with np.load(WORK / f"signals{tag}.npz", allow_pickle=False) as f:
            signals[tag] = f["x"]
        batch = np.load(WORK / f"entrada{tag}.npy", allow_pickle=False)
        for r, n, s, g, x, mat, m in zip(
            base, net, seq, geo, signals[tag], batch, banco520.read(tag), strict=True
        ):
            assert r["tag"] == tag and all(
                r[k] == m[k]
                for k in ("key", "seed", "sha", "pair", "start", "case", "T", "crf")
            )
            assert np.array_equal(feature(r, x), mat)
            out.append(compute(dict(r, visible=assess(x), geo=g, zones=zone(x)), n, s))
    np.savez_compressed(SIGNALS, **signals)
    return out


def check(rows):
    assert len(rows) == len({r["key"] for r in rows}) == 432
    assert len({r["sha"] for r in rows}) == 431
    assert len({r["seed"] for r in rows}) == 48
    assert Counter(r["case"] for r in rows) == dict(llega=144, detenida=144, nula=144)
    assert Counter(r["tag"] for r in rows) == dict(examen=144, replica=144, extra=144)
    assert (
        sum(target(r) for r in rows) == 54
        and sum(7 <= (r["T"] or 0) < 8 for r in rows) == 54
    )
    seen = {}
    for r in rows:
        assert 31065001 <= r["seed"] <= 31067016
        assert r == compute(r, r["neural"], r["seq"])
        signature = [label(r[k]) for k in METHODS]
        assert seen.setdefault(r["sha"], signature) == signature
        p, q = r["496"], r["520"]
        assert not p or p == q
        if q:
            assert r["origin"] is not None and q["at"] <= r["origin"] + 9.90001
            assert (q["side"] == 1 and q["t"] is None) or (
                q["side"] == -1 and 0 < q["t"] < 8
            )
        if p != q:
            assert r["tracked"] and abs(q["at"] - r["origin"] - 9.9) < 1e-6


def replay(rows):
    import torch, inferir493, inferir500, inferir512, inferir517
    from datos500 import feature

    torch.set_num_threads(1)
    peak = 0.0
    with np.load(SIGNALS, allow_pickle=False) as f:
        for tag in TAGS:
            sub = [r for r in rows if r["tag"] == tag]
            x = f[tag]
            assert all(r["visible"] == assess(m) for r, m in zip(sub, x, strict=True))
            dual = inferir493.predict(x)
            temp = [dict(r, dual=d) for r, d in zip(sub, dual, strict=True)]
            mat = np.stack([feature(r, a) for r, a in zip(temp, x, strict=True)])
            for old, t, n, s, g, m in zip(
                sub,
                temp,
                inferir500.predict(mat),
                inferir512.predict(x),
                inferir517.predict(x),
                x,
                strict=True,
            ):
                for model, z in [
                    ("dual", t["dual"]),
                    ("neural", n),
                    ("seq", s),
                    ("geo", g),
                ]:
                    for k in ("event", "point", "late", "before"):
                        peak = max(peak, abs(z[k] - old[model][k]))
                for k in inferir512.FIELDS:
                    peak = max(
                        peak,
                        float(
                            np.max(
                                abs(np.array(s["curve"][k]) - old["seq"]["curve"][k])
                            )
                        ),
                    )
                assert zone(m) == old["zones"]
                peak = max(
                    peak,
                    float(
                        np.max(np.abs(np.array(g["weights"]) - old["geo"]["weights"]))
                    ),
                )
                q = blinded(dict(t, geo=g, zones=zone(m)), n, s)
                assert q["reason520"] == old["reason520"]
                for k in METHODS:
                    a, b = q[k], old[k]
                    assert bool(a) == bool(b)
                    if a:
                        assert a["side"] == b["side"]
                        peak = max(peak, abs((a["t"] or 0) - (b["t"] or 0)))
    assert peak < 1e-4
    print("Desviación máxima", peak)


def export(rows):
    keys = "tag seed key sha crf glove neighbor motion light family contrast case T limit tracked".split()
    with (HERE / "Comparacion520.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                *keys,
                *[v + k for k in METHODS[:3] for v in ["T", "errorTipo"]],
                "nueva",
                "motivo",
                "prefijo",
                "revision",
                "corroborado",
                "ruidoLocal",
                "Tlocal",
                "celdas",
                "referencias",
                "relojFijo",
                *[f"llegada{i}" for i in range(4)],
                "apoyoTardio",
                "Tzonas",
                "nZonas",
                "confirma",
                "global",
                "T517",
                "p517",
                *OMIT,
            ]
        )
        for r in rows:
            m = r["first"]
            w.writerow(
                [
                    *[r[k] for k in keys],
                    *[a for k in METHODS[:3] for a in [label(r[k]), type_error(r, k)]],
                    int(bool(r["520"] and not r["496"])),
                    r["reason520"],
                    m["reason"],
                    r["review"]["reason"],
                    m["confirmed"],
                    m.get("noise"),
                    m.get("time"),
                    r["visible"]["cells"],
                    r["visible"]["refs"],
                    r["seq"]["point"],
                    *r["seq"]["curve"]["arrived"],
                    r["seq"]["support"],
                    r["zones"]["time"],
                    r["zones"]["n"],
                    r["zones"]["confirmed"],
                    r["common"]["reason"],
                    r["geo"]["point"],
                    r["geo"]["event"],
                    *[label(r[k]) for k in OMIT],
                ]
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--recalcular", action="store_true")
    p.add_argument("--red", action="store_true")
    a = p.parse_args()
    verify(archive=a.recalcular)
    rows = (
        list(map(json.loads, ARCHIVE.read_text().splitlines()))
        if a.recalcular
        else records()
    )
    check(rows)
    if a.red or not a.recalcular:
        replay(rows)
    if not a.recalcular:
        ARCHIVE.write_text(
            "".join(
                json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n" for r in rows
            )
        )
    export(rows)
    report(rows, METHODS)
