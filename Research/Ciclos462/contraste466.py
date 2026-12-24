"""Extensión independiente. Las 48 manos iniciales conservan su resultado original."""

import sys
import json
from hashlib import sha256
from datos464 import HERE
from politica465 import reader
from metricas460 import compare, mark

SEAL = HERE / "SelloExtra466.json"


def variants(r):
    s = reader(r, adjust=False)[0]
    weak = (
        (r["center"]["score"] or 0) < 0.45
        and (r["opt"] or 0) >= 0.5
        and r["deep"]["end"] < 0.85
    )
    return s, None if weak else s


def manifest():
    return {
        k: sha256((HERE / k).read_bytes()).hexdigest()
        for k in (
            "DecisionExtra466.md",
            "Sello466.json",
            "extension466.py",
            "contraste466.py",
        )
    }


def evaluate(rr):
    changed = []
    for r in rr:
        s, v = variants(r)
        if "sinTiempo" in r:
            assert s == r["sinTiempo"]
        r.update({"466S": s, "466V": v})
        if s != v:
            changed.append(dict(key=r["key"], outcome=mark(r, s)))
    d = {"vetoes": changed}
    for k, g in [
        ("total", rr),
        ("lentos", [r for r in rr if r["T"] and 6 <= r["T"] < 8]),
        ("largos", [r for r in rr if r["T"] and r["T"] >= 8]),
    ]:
        d[k] = {
            m: compare(g, m, "460")
            for m in ("448", "454", "460", "466", "466S", "466V")
        }
    d["vs454"] = {m: compare(rr, m, "454") for m in ("466S", "466V")}
    a, b = d["total"]["460"], d["total"]["466S"]
    d["improved"] = (
        b["point"] > a["point"]
        and b["hit"] > a["hit"]
        and a["mae"] is not None
        and b["mae"] < a["mae"]
        and not any(q["new_fp"] or q["new_wrong"] for q in (b, d["vs454"]["466S"]))
    )
    return d


def main():
    from evaluar442 import worker_init
    from extension466 import TAG, banco466
    from lector466 import verify
    from combinar465 import run

    worker_init()
    verify()
    assert manifest() == json.loads(SEAL.read_text())
    banco466.verify_identity()
    rr = run(TAG)
    mainrows = list(
        map(json.loads, (HERE / "Evaluacion466.jsonl").read_text().splitlines())
    )
    assert len(rr) == 144 and len({r["seed"] for r in rr}) == 16
    for k in ("key", "sha", "seed"):
        assert not set(r[k] for r in rr).intersection(r[k] for r in mainrows)
    for r, meta in zip(rr, banco466.read(TAG), strict=True):
        assert all(
            r[k] == meta[k] for k in ("key", "sha", "seed", "crf", "start", "case", "T")
        )
        r["466"], r["reason"] = reader(r)
    out = dict(exploratory=evaluate(mainrows), extra=evaluate(rr))
    (HERE / "Extra466.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in rr)
    )
    (HERE / "Contraste466.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
    for k, d in out.items():
        print(
            k,
            [
                (m, v["point"], v["hit"], round(v["mae"] or 0, 4), v["fp"], v["wrong"])
                for m, v in d["total"].items()
            ],
            d["improved"],
            len(d["vetoes"]),
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["--sellar"]:
        with SEAL.open("x") as f:
            f.write(json.dumps(manifest(), indent=2) + "\n")
    else:
        main()
