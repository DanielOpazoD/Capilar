"""Auditar el contraste exploratorio posterior sin depender de los MP4 originales."""

import json
from comparar239 import series, group, compare, matched, report, ROOT
from consenso234 import consensus, SEEDS, digest


def summarize(rows):
    for r in rows:
        choice = consensus(r)
        if "consenso" in r:
            assert r["consenso"] == choice
        r["consenso"] = choice
    return {k: report(rows, k) for k in ("220", "232", "238", "consenso")}


def audit():
    for name, value in group("SelloExtra").items():
        assert (
            digest(ROOT / ("consenso234.py" if name == "concordancia.py" else name))
            == value
        )
    main, _, full = series()
    fresh = group("Extra")
    assert len(fresh) == 576 and {r["seed"] for r in fresh} == set(SEEDS)
    from collections import defaultdict

    by_file = defaultdict(list)
    for row in fresh:
        by_file[row["sha"]].append(row)
    twins = [v for v in by_file.values() if len(v) > 1]
    assert len(by_file) == 575 and len(twins) == 1
    left, right = twins[0]
    assert left["seed"] == right["seed"] and (left["T"] is None) != (right["T"] is None)
    assert all(
        left[k] == right[k]
        for k in ("220", "232", "238", "consenso", "f25", "f50", "f100")
    )
    assert len({r["key"] for r in fresh}) == 576
    for col in ("seed", "key", "sha"):
        assert {r[col] for r in fresh}.isdisjoint(r.get(col) for r in full)
    for i, r in enumerate(fresh):
        if i % 72 == 0 or any(
            bool(r[k]) != bool(r["consenso"]) for k in ("232", "238")
        ):
            assert 0 <= r["delta"] < 0.001
    groups = {
        "extra": fresh,
        "slow": [r for r in fresh if r["T"] is not None and 6 <= r["T"] < 8],
        "exam": main,
        "archive": full,
    }
    results = {k: summarize(v) for k, v in groups.items()}
    new = {
        k: [
            r["key"]
            for r in v
            if compare(r, "consenso")[1] and not compare(r, "232")[1]
        ]
        for k, v in groups.items()
    }
    a, b = results["extra"]["232"], results["extra"]["consenso"]
    criteria = dict(
        noAdded=not any(new.values()),
        moreValid=b["valid"] > a["valid"],
        moreHits=b["hit"] > a["hit"],
        precision=b["precision"] >= a["precision"],
        mae=b["mae"] <= a["mae"],
        large=b["large"] <= a["large"],
    )
    return dict(
        groups=results,
        uniqueFiles=len(by_file),
        identicalPairs=[[r["key"] for r in v] for v in twins],
        extraRechecked=sum("delta" in r for r in fresh),
        added=new,
        changes={k: matched(v, "232", "consenso") for k, v in groups.items()},
        criteria=criteria,
        passed=all(criteria.values()),
    )


if __name__ == "__main__":
    r = audit()
    p = ROOT / "Concordancia.json"
    if not p.exists():
        p.write_text(json.dumps(r, indent=1, allow_nan=False) + "\n")
    assert group("Concordancia") == r
    for key, g in r["groups"].items():
        print(
            key,
            [
                (k, v["positive"], v["valid"], v["hit"], v["fp"], round(v["mae"], 5))
                for k, v in g.items()
            ],
        )
    print(r["criteria"], r["extraRechecked"])
