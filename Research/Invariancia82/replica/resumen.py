"""Comparación secundaria reproducible con la biblioteca estándar."""

import json
from pathlib import Path
from statistics import mean
from random import Random

ROOT = Path(__file__).resolve().parent


def evaluate():
    rows = json.loads((ROOT / "Lecturas.json").read_text())
    assert len({r["key"] for r in rows}) == len(rows) == 576
    groups = [rows[i : i + 6] for i in range(0, len(rows), 6)]
    for j, h in enumerate(groups):
        assert {r["seed"] for r in h} == {3710001 + j}
        assert [r["slot"] for r in h] == list(range(6))
        assert 6 <= h[0]["T"] == h[2]["T"] <= 9.5 and not any(
            h[i]["T"] for i in [1, 3, 4, 5]
        )
        for r in h:
            assert bool(r["event"]) == bool(r["adjusted"])
            if r["event"]:
                assert r["event"]["at"] == r["adjusted"]["at"]
                assert abs(r["event"]["t90"] - r["adjusted"]["t90"]) <= 0.250001
    out = {}

    def error(r, k):
        e = r[k]
        if e and r["T"] and e["at"] + 1e-7 >= r["start"] + r["T"]:
            return abs(e["t90"] - r["T"])

    for name, k in [("81", "base"), ("82", "event"), ("82B", "adjusted")]:
        errs = [e for r in rows if (e := error(r, k)) is not None]
        fp = [r["key"] for r in rows if r[k] and error(r, k) is None]
        both = sum(
            all((v := error(h[i], k)) is not None and v < 0.5 for i in (0, 2))
            for h in groups
        )
        out[name] = dict(
            valid=len(errs),
            hit=sum(a < 0.5 for a in errs),
            both=both,
            mae=mean(errs) if errs else None,
            fp=fp,
        )
    delta = [
        [
            error(r, "adjusted") - error(r, "event")
            for r in h
            if error(r, "event") is not None
        ]
        for h in groups
    ]
    rng = Random(8282)
    boot = []
    for _ in range(10000):
        sample = [v for h in rng.choices(delta, k=len(groups)) for v in h]
        if sample:
            boot.append(sum(sample) / len(sample))
    boot.sort()
    out["differenceCI"] = (
        [boot[int(p * (len(boot) - 1))] for p in (0.025, 0.975)] if boot else None
    )
    out["changed"] = sum(r["event"] != r["adjusted"] for r in rows)
    return out


if __name__ == "__main__":
    out = evaluate()
    (ROOT / "Resultados.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out)
