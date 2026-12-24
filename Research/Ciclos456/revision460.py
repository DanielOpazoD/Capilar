"""Hipótesis posterior al examen 460. Evaluar por separado en manos inéditas."""

import json
from hashlib import sha256
from datos458 import HERE
from metricas460 import compare, mark

SEAL = HERE / "SelloRevision460.json"


def safeguard(result, prior, distortion):
    if result and not prior and distortion > 0.04:
        return None
    return result


def analyze(path):
    from lector460 import analyze as single

    verify()
    obs = single(path)
    obs["revision"] = safeguard(
        obs["T90"], obs.get("prior454"), obs.get("contrastError")
    )
    return obs


def manifest():
    return {
        k: sha256((HERE / k).read_bytes()).hexdigest()
        for k in [
            "Sello460.json",
            "adicional460.py",
            "revision460.py",
            "DecisionRevision460.md",
        ]
    }


def verify():
    from lector460 import verify as base

    base()
    assert manifest() == json.loads(SEAL.read_text())


def assess(rows):
    for r in rows:
        r["460R"] = safeguard(r["460"], r["454"], r["gpu"]["error"])
    groups = {"todos": rows, "lentos": [r for r in rows if r["T"] and 6 <= r["T"] < 8]}
    for c in [0, 18, 28]:
        groups["crf" + str(c)] = [r for r in rows if r["crf"] == c]
    return {
        k: {m: compare(g, m) for m in ("448", "454", "460", "460R")}
        | {"vs454": compare(g, "460R", "454")}
        for k, g in groups.items()
    }


def test():
    from evaluar442 import worker_init
    from adicional460 import TAG, banco460
    from politica460 import reader
    from combinar460 import run

    worker_init()
    verify()
    banco460.verify_identity()
    rows = run(TAG)
    assert len(rows) == 144 and len({r["seed"] for r in rows}) == 16
    old = list(map(json.loads, (HERE / "Evaluacion460.jsonl").read_text().splitlines()))
    for k in ("key", "sha", "seed"):
        assert not {r[k] for r in rows}.intersection(r[k] for r in old)
    for r, meta in zip(rows, banco460.read(TAG), strict=True):
        assert all(
            r[k] == meta[k] for k in ("key", "sha", "seed", "T", "case", "crf", "start")
        )
        r["460"], r["reason"] = reader(r)
    report = {"exploratorio": assess(old), "prospectivo": assess(rows)}
    report["cambios"] = [
        dict(key=r["key"], before=mark(r, r["460"]), after=mark(r, r["460R"]))
        for r in rows
        if r["460"] != r["460R"]
    ]
    (HERE / "Revision460.json").write_text(
        json.dumps(report, allow_nan=False, indent=2) + "\n"
    )
    (HERE / "Extra460.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in rows)
    )
    print(
        {
            k: [v["point"], v["hit"], v["mae"], v["fp"], v["wrong"], v["new_fp"]]
            for k, v in report["prospectivo"]["todos"].items()
        }
    )


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--sellar"]:
        with SEAL.open("x") as f:
            f.write(json.dumps(manifest(), indent=2) + "\n")
    else:
        test()
