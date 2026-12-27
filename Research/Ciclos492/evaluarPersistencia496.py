"""Auditoría retrospectiva con Evaluacion490. No interviene en la inferencia."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

from metricas448 import mark

import persistencia496

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "Ciclos486" / "Evaluacion490.jsonl"
SIGNALS = ("trajectory", "recenter", "stability", "local", "occlusion", "stationary")
BASES = ("478R", "490")


def scored(row):
    signals = {k: row[k] for k in SIGNALS}
    p = persistencia496.predict(signals)
    assert p == persistencia496.predict(row)
    json.dumps(p, allow_nan=False)
    raw = None
    if p["time"] is not None:
        assert row["valid"] and not p["veto"]
        t = p["time"]
        raw = dict(
            at=row["origin"] + 9.9, side=-1 if t < 8 else 1, t=t if t < 8 else None
        )
    if p["side8"] is not None:
        assert raw["side"] == p["side8"]
    return dict(
        row, persistence=p, raw=raw, resolved=raw if p["side8"] is not None else None
    )


def stats(rows, mode):
    count = Counter()
    for r in rows:
        count.update(mark(r, r[mode]))
    out = {
        k: count[k]
        for k in (
            "positive",
            "control",
            "emitted",
            "useful",
            "point",
            "hit",
            "correctLong",
            "fp",
            "early",
            "detenida",
            "nula",
            "wrong",
        )
    }
    out["mae"] = round(count["error"] / count["point"], 5) if count["point"] else None
    return out


def group(rows):
    detail = dict(
        hands=len({r["seed"] for r in rows}),
        raw=stats(rows, "raw"),
        resolved=stats(rows, "resolved"),
    )
    detail["reasons"] = dict(
        Counter(r["persistence"]["reason"] for r in rows if r["T"])
    )
    for base in BASES:
        extra = [r for r in rows if r[base] is None]
        veto = [r for r in rows if r["persistence"]["veto"]]
        detail[base] = dict(
            baseline=stats(rows, base),
            additional=stats(extra, "resolved"),
            rawAdditional=stats(extra, "raw"),
            vetoed=stats(veto, base),
        )
    cases = [r for r in rows if r["case"] != "llega"]
    detail["vetoControls"] = sum(r["persistence"]["veto"] for r in cases)
    detail["vetoRecoveries"] = sum(r["persistence"]["veto"] for r in rows if r["T"])
    return detail


def report(rows):
    d = dict(all=group(rows))
    seeds = {r["seed"] for r in rows if 7.5 <= (r["T"] or 0) <= 8.5}
    d["band"] = group([r for r in rows if r["seed"] in seeds])
    for k in ("crf", "glove", "motion", "neighbor", "contrast"):
        for v in sorted({r[k] for r in rows}):
            sub = [r for r in rows if r[k] == v]
            d[f"{k}-{v}"] = stats(sub, "resolved")
    return d


def main():
    raw = list(map(json.loads, ARCHIVE.read_text().splitlines()))
    assert len(raw) == 864 == len({v["key"] for v in raw})
    rows = list(map(scored, raw))
    test = [r for r in rows if r["tag"] in ("replica", "extra")]
    exam = [r for r in rows if r["tag"] == "examen"]
    assert len(exam) == 288 and len(test) == 576
    assert not {r["seed"] for r in exam} & {r["seed"] for r in test}
    results = dict(
        model=sha256(Path(persistencia496.__file__).read_bytes()).hexdigest(),
        archive=sha256(ARCHIVE.read_bytes()).hexdigest(),
        exam=report(exam),
        held=report(test),
    )
    for k in ("replica", "extra"):
        results[k] = group([r for r in test if r["tag"] == k])
    for block, g in [("exam", exam), ("held", test)]:
        out = []
        for r in g:
            if r["resolved"] and (r["490"] is None or not r["T"]):
                m = mark(r, r["resolved"])
                out.append(
                    dict(
                        seed=r["seed"],
                        crf=r["crf"],
                        case=r["case"],
                        goal=r["T"],
                        time=r["resolved"]["t"],
                        side=r["resolved"]["side"],
                        useful=bool(m["useful"]),
                        wrong=bool(m["wrong"]),
                        fp=bool(m["fp"]),
                    )
                )
        results[block]["extrasOrFalse"] = out
    (HERE / "Persistencia496.json").write_text(
        json.dumps(results, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
