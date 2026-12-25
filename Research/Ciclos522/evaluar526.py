"""Examen único de los lectores sobre películas individuales mantenidas fuera del ajuste."""

from collections import Counter
import csv, json
import numpy as np
import torch
from rutas526 import HERE
from lector526 import interpret, verify
from politica526 import OMIT
from metricas526 import report, type_error
from evaluar502 import label
import inferir525, auditar523, controles523, contraste524

METHODS = ("496", "520", "520R", "526", *OMIT)


def save(name, data):
    (HERE / name).write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


def read():
    with np.load(HERE / "Entradas526.npz", allow_pickle=False) as z:
        meta = json.loads(z["meta"].item())
        signals = list(map(json.loads, json.loads(z["features"].item())))
        x = z["x"]
    assert len(meta) == len(signals) == len(x) == len({r["key"] for r in meta}) == 648
    assert {r["seed"] for r in meta} == {
        31071000 + 1000 * i + j for i in range(3) for j in range(1, 25)
    }
    assert Counter(r["case"] for r in meta) == dict(llega=216, detenida=216, nula=216)
    for n in (502, 508, 514, 520):
        previous = HERE.parent / f"Ciclos{n - 4}" / f"Evaluacion{n}.jsonl"
        assert {r["sha"] for r in meta}.isdisjoint(
            json.loads(line)["sha"] for line in previous.read_text().splitlines()
        )
    return meta, signals, x


def assess(meta, signals, x):
    net = inferir525.predict(x)
    seen = {}
    rows = []
    tested = 0
    for i, (r, s, m, v) in enumerate(zip(meta, signals, x, net, strict=True)):
        assert not set(s).intersection(("T", "case", "seed", "sha", "crf", "family"))
        raw = m if "reject" not in s else None
        q = interpret(s, raw, v, True)
        a = q["526"]
        if q["496"]:
            assert q["496"] == a
        elif a:
            assert q["tracked"] and abs(a["at"] - q["origin"] - 9.9) < 1e-6
            assert (a["side"] == 1 and a["t"] is None) or (
                a["side"] == -1 and 0 < a["t"] < 8
            )
        decisions = [label(q[k]) for k in METHODS]
        assert seen.setdefault(r["sha"], decisions) == decisions
        if i % 9 == 0 or a != q["496"]:
            one = interpret(s, raw)
            assert one["reason526"] == q["reason526"] and label(one["526"]) == label(a)
            tested += 1
        q.update(r)
        rows.append(q)
    assert sum(8 <= (r["T"] or 0) <= 8.5 for r in rows) == 81
    save("Paridad526.json", dict(files=len(rows), unique=len(seen), individual=tested))
    return rows


def export(rows):
    with (HERE / "Comparacion526.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        keys = "tag seed key crf family case T valid tracked".split()
        w.writerow(
            [
                *keys,
                *[v + k for k in METHODS[:4] for v in ("salida", "error")],
                "motivo",
                "tRed",
                "apoyo",
                "tMalla",
                *OMIT,
            ]
        )
        for r in rows:
            w.writerow(
                [
                    *[r[k] for k in keys],
                    *[v for k in METHODS[:4] for v in (label(r[k]), type_error(r, k))],
                    r["reason526"],
                    r.get("red", {}).get("point"),
                    r.get("red", {}).get("sustain"),
                    r.get("zones", {}).get("time"),
                    *[label(r[k]) for k in OMIT],
                ]
            )
    with (HERE / "Evaluacion526.jsonl").open("w") as f:
        for r in rows:
            keys = (
                "tag seed key sha crf family case T start origin limit glove neighbor valid tracked reason526 red patches zones".split()
                + list(METHODS)
            )
            f.write(
                json.dumps(
                    {k: r.get(k) for k in keys}, ensure_ascii=False, allow_nan=False
                )
                + "\n"
            )


def main():
    verify(True)
    torch.set_num_threads(1)
    meta, signals, x = read()
    rows = assess(meta, signals, x)
    export(rows)
    report(rows, METHODS)
    save("Intervenciones522.json", auditar523.audit(x))
    save("Controles523.json", controles523.audit(x, rows))
    save("Contraste524.json", contraste524.audit(rows, x))


if __name__ == "__main__":
    main()
