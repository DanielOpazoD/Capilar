"""Evaluación exploratoria del veto en las tres colecciones anteriores."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from freno506 import INPUTS, predict, _review, conflict

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build" / "ciclos498" / "historico.json"
LAST = HERE.parent / "Ciclos498" / "Evaluacion502.jsonl"
REPORT = HERE / "Desarrollo506.json"


def read():
    earlier = json.loads(WORK.read_text())
    assert len(earlier) == 2016 and all(
        31041000 < r["seed"] < 31049000 for r in earlier
    )
    groups = {
        "490": [r for r in earlier if r["seed"] < 31045000],
        "496": [r for r in earlier if r["seed"] >= 31045000],
        "502": list(map(json.loads, LAST.read_text().splitlines())),
    }
    assert [len(rows) for rows in groups.values()] == [1008, 1008, 576]
    assert len({r["seed"] for g in groups.values() for r in g}) == 288
    return groups


def reduced(r):
    return {k: r.get(k) for k in INPUTS}


def band(r):
    t = r["T"]
    if t is None:
        return "control"
    if r["valid"] and t > r["origin"] + 9.9 - r["start"]:
        return "premature"
    return (
        "short" if t < 7 else "before" if t < 8 else "target" if t <= 8.5 else "later"
    )


def summary(rows):
    counts = Counter(map(band, rows))
    return dict(
        n=len(rows),
        hands=len({r["seed"] for r in rows}),
        **{
            k: counts[k]
            for k in ["control", "premature", "short", "before", "target", "later"]
        },
    )


def run():
    sys.path.insert(0, str(LAST.parent))
    from politica502 import classify

    groups = read()
    rows = [r for g in groups.values() for r in g]
    for r in rows:
        assert predict(r) == predict(reduced(r))
        if r["496"] is not None:
            assert predict(r)["veto"] is False and predict(r)["score"] == 0
    abstain = [r for r in rows if r["496"] is None]
    tracked = [r for r in abstain if r["valid"] and r["tracked"]]
    proposal = [r for r in abstain if classify(r)[0]]
    accepted = [r for r in abstain if not predict(reduced(r))["veto"]]
    previous = {r["key"] for r in proposal}
    keys = {r["key"] for r in accepted}
    assert len(previous) == len(proposal) and len(keys) == len(accepted)

    def count(**kwargs):
        return summary(
            [r for r in tracked if not _review(reduced(r), **kwargs)["veto"]]
        )

    wide = [
        r
        for r in tracked
        if r["T"] and 7 <= r["T"] <= 8.5 and (r["residual"].get("estimate") or 0) >= 8
    ]
    alone = [
        r for r in wide if conflict(r["residual"]["rate"], r["residual"]["estimate"])
    ]
    detail = []
    for name, g in groups.items():
        for r in g:
            if not r["496"] and r["key"] in previous | keys:
                z = r["residual"]
                detail.append(
                    dict(
                        collection=name,
                        key=r["key"],
                        seed=r["seed"],
                        crf=r["crf"],
                        T=r["T"],
                        original=r["key"] in previous,
                        **predict(reduced(r)),
                        estimate=z["estimate"],
                        rate=z["rate"],
                        sd=max(r["neural"]["pointSD"], r["neural"]["beforeSD"]),
                    )
                )
    return dict(
        source={
            path.name: sha256(path.read_bytes()).hexdigest()
            for path in (
                WORK,
                LAST,
                HERE / "freno506.py",
                LAST.parent / "politica502.py",
            )
        },
        rows=summary(rows),
        existing=len(rows) - len(abstain),
        abstained=summary(abstain),
        tracked=summary(tracked),
        proposals=summary(proposal),
        accepted=summary(accepted),
        bySource={
            name: dict(
                original=summary([r for r in g if r["key"] in previous]),
                accepted=summary([r for r in g if r["key"] in keys]),
            )
            for name, g in groups.items()
        },
        removed=summary([r for r in proposal if r["key"] not in keys]),
        added=summary([r for r in accepted if r["key"] not in previous]),
        ablation=dict(
            neither=count(dispersion=None, margin=None),
            onlySD=count(margin=None),
            onlyConflict=count(dispersion=None),
            both=count(),
        ),
        sensitivity=dict(
            arrival={str(x): count(arrival=x) for x in (0.75, 0.80, 0.85, 0.90)},
            dispersion={
                str(x): count(dispersion=x) for x in (0.10, 0.15, 0.20, 0.25, 0.30)
            },
            margin={str(x): count(margin=x) for x in (0.25, 0.50, 0.75, 1.0)},
        ),
        outside=dict(candidates=summary(wide), vetoedByConflictAlone=summary(alone)),
        details=detail,
    )


if __name__ == "__main__":
    data = run()
    REPORT.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(REPORT, data["accepted"])
