"""Análisis exploratorio posterior. No interviene en la regla de medición."""

import json
from statistics import median, mean
from verificar161 import ROOT, read, suffix, score, stats


def gap(rows, k):
    e = [r for r in rows if score(r, r[k])["valid"]]
    if not e:
        return None
    start = [r[k]["onset"] - r["start"] for r in e]
    duration = [r[k]["t90"] - r["T"] for r in e]
    end = [a + b for a, b in zip(start, duration)]
    return dict(
        n=len(e),
        maeStart=mean(map(abs, start)),
        maeEnd=mean(map(abs, end)),
        maeDuration=mean(map(abs, duration)),
        lateStart=sum(x > 0.5 for x in start),
        large=sum(abs(a) >= 1 for a in duration),
        largeWithGoodStart=sum(
            abs(a) >= 1 and abs(b) < 0.15 for a, b in zip(duration, start)
        ),
        withinHalf=sum(abs(a) < 0.5 for a in duration),
    )


def paired(rows):
    a = [
        r
        for r in rows
        if score(r, r["event"])["valid"] and score(r, r["prior154"])["valid"]
    ]
    added = [r for r in rows if r["event"] and not r["prior154"]]
    assert all(r["event"] or not r["prior154"] for r in rows)
    change = [
        abs(r["event"]["t90"] - r["T"]) - abs(r["prior154"]["t90"] - r["T"]) for r in a
    ]
    return dict(
        both=len(a),
        better=sum(v < -1e-6 for v in change),
        worse=sum(v > 1e-6 for v in change),
        gained=sum(
            score(r, r["event"])["hit"] and not score(r, r["prior154"])["hit"]
            for r in a
        ),
        lost=sum(
            not score(r, r["event"])["hit"] and score(r, r["prior154"])["hit"]
            for r in a
        ),
        before=gap(a, "prior154"),
        after=gap(a, "event"),
        added=stats(added, "event"),
        all=gap(rows, "event"),
    )


def separation():
    entries = json.loads((ROOT / "r156/Codec.json").read_text())
    files = {
        "crf27": {r["key"]: r for r in read("LecturasEstres.json")},
        "rgb0": {
            r["key"]: r
            for r in json.loads((ROOT / "r156/Lecturasrgb0.json").read_text())
        },
    }
    out = {}
    for k, rows in files.items():
        measured = []
        for e in entries:
            a, b = (rows[x] for x in e["keys"])
            first = e["variants"][k]["first"]
            t = a["T"]
            ref = e["variants"]["rgb0"]["first"]
            assert ref is not None and t is not None and b["T"] is None
            measured.append(
                dict(
                    seed=a["seed"],
                    T=t,
                    first=first,
                    advance=t - first if first is not None else None,
                    delay=first - ref if first is not None else None,
                    hit=score(a, a["event"])["hit"],
                    valid=score(a, a["event"])["valid"],
                    fp=bool(b["event"]),
                )
            )
        seen = [m for m in measured if m["first"] is not None]
        out[k] = dict(
            seen=len(seen),
            medianLead=median(r["advance"] for r in seen),
            afterT=sum(r["advance"] < -1e-4 for r in seen),
            after10=sum(r["first"] > 10 for r in seen),
            earlierThanRGB=sum(r["delay"] < -1e-4 for r in seen),
            lateHalf=sum(r["delay"] >= 0.4999 for r in seen),
            rows=measured,
        )
    return out


def main():
    banks = {k: read(f"Lecturas{v}.json") for k, v in suffix.items()}
    allrows = sum(banks.values(), [])
    data = dict(
        byBank={k: paired(rows) for k, rows in banks.items()},
        combined=paired(allrows),
        slow=paired([r for r in allrows if 6 <= (r["T"] or 0) < 8]),
        separation=separation(),
    )
    (ROOT / "r161/Huella.json").write_text(
        json.dumps(data, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
