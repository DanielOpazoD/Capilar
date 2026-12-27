"""Comprobación adicional de 16 manos. No recalibra ni vuelve a entrenar."""

import json
from extension472 import banco472, TAG
from datos470 import HERE
from combinar471 import run
from metricas472 import PRIOR, groups, compare
from lector472 import verify
from politica472 import reader
from revision472 import revised


def variants(rows):
    for r in rows:
        r["472T"] = reader(r, expand=False)[0]
        r["472R"], r["reasonR"] = revised(r)
        if r["472T"]:
            assert r["466S"]
        if "sinApertura" in r:
            assert r["472T"] == r["sinApertura"]
    return rows


def report(rows):
    return {
        key: {m: compare(g, m, "466S") for m in (*PRIOR, "472", "472T", "472R")}
        for key, g in groups(rows).items()
    } | {
        code: {m: compare(rows, name, m) for m in PRIOR}
        for code, name in [("safety", "472"), ("safetyT", "472T"), ("safetyR", "472R")]
    }


def main():
    from evaluar442 import worker_init

    worker_init()
    verify()
    banco472.verify_identity()
    primary = list(
        map(json.loads, (HERE / "Evaluacion472.jsonl").read_text().splitlines())
    )
    rows = run(TAG)
    assert len(rows) == 144 and len({r["seed"] for r in primary + rows}) == 64
    assert not {r["sha"] for r in primary} & {r["sha"] for r in rows}
    for r in rows:
        r["472"], r["reason"] = reader(r)
    variants(rows)
    variants(primary)
    seen = {}
    for r in rows:
        assert seen.setdefault(r["sha"], r["472"]) == r["472"]
    (HERE / "Extra472.jsonl").write_text(
        "".join(json.dumps(r, allow_nan=False) + "\n" for r in rows)
    )
    d = {
        "primary": report(primary),
        "extra": report(rows),
        "pooled": report(primary + rows),
    }
    (HERE / "Contraste472.json").write_text(
        json.dumps(d, allow_nan=False, indent=2) + "\n"
    )
    for name, part in d.items():
        for key in ["total", "total_lentos"]:
            for m in ["460", "466S", "472", "472T", "472R"]:
                v = part[key][m]
                print(
                    name,
                    key,
                    m,
                    *[
                        v[k]
                        for k in [
                            "eligible",
                            "point",
                            "hit",
                            "fp",
                            "wrong",
                            "correctLong",
                            "mae",
                            "commonMAE",
                        ]
                    ],
                )


if __name__ == "__main__":
    main()
