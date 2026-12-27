"""Auditoría retrospectiva de los errores de 496 como datos de desarrollo."""

from collections import Counter
from statistics import median
import csv, json
from rutas502 import HERE


def audit(rows):
    active = [r for r in rows if r["T"] and r["T"] >= 8]
    groups = {(r["seed"], r["crf"], r["case"]): r for r in rows}
    records = []
    for r in active:
        v = r["496"]
        if not v or v["side"] != -1:
            continue
        a = r["seed"]
        stop = groups[a, r["crf"], "detenida"]
        rgb = groups[a, 0, "llega"]
        l = r["local"]
        w = r["windows"]
        z = r["tissue"]
        n = r["dual"]
        estimates = [
            r[k]["late"] for k in ("clock", "boundary", "deep", "long", "dual")
        ]
        offset = r["origin"] - r["start"]
        change = r["T"] - v["t"]
        earlier = [
            r[k]["point"] < 8 for k in ("clock", "boundary", "deep", "long", "dual")
        ]
        records.append(
            dict(
                hand=a,
                crf=r["crf"],
                key=r["key"],
                T=r["T"],
                returned=v["t"],
                under=change,
                originOffset=offset,
                remaining=change - offset,
                prior478=r["478R"]["t"],
                corrected489=r["489T"]["t"],
                tracked=r["tracked"],
                contrast=r["contrast"],
                family=r["family"],
                glove=r["glove"],
                neighbor=r["neighbor"],
                motion=r["motion"],
                before=sum(earlier),
                medianLate=median(estimates),
                color8=l.get("observed8"),
                colorEnd=l.get("end"),
                region8=z["observed8"],
                regionEnd=z["deficit"],
                regionalCross=z["crossing"],
                window=w["candidate"],
                confirmed=w["time"],
                why=z["reason"],
                crossed=n["event"],
                twinScore=n["event"] - stop["dual"]["event"],
                twinFP=bool(stop["496"]),
                sameFile=stop["sha"] == r["sha"],
                rgbSide=rgb["496"]["side"] if rgb["496"] else None,
            )
        )
    assert len(records) == 21 and len({r["hand"] for r in records}) == 16
    out = {}
    for name, sub in (
        ("all", records),
        ("target", [r for r in records if r["T"] <= 8.5]),
    ):
        out[name] = dict(
            n=len(sub),
            hands=len({r["hand"] for r in sub}),
            medianUnder=median(r["under"] for r in sub),
            maxOffset=max(abs(r["originOffset"]) for r in sub),
            remainsEarly=sum(r["returned"] + r["originOffset"] < 8 for r in sub),
            clocksBefore8=dict(Counter(str(r["before"]) for r in sub)),
            scoreAtLeast90=sum(r["crossed"] >= 0.90 for r in sub),
            tissue=dict(Counter(r["why"] for r in sub)),
            tracking=sum(r["tracked"] for r in sub),
            compression=dict(Counter(str(r["crf"]) for r in sub)),
            local8=sum(r["color8"] is not None for r in sub),
            deficit=sum((r["color8"] or 0) > 0.1 for r in sub),
            lateRegional=sum((r["regionalCross"] or 0) >= 8 for r in sub),
            sameFile=sum(r["sameFile"] for r in sub),
            blind=sum(r["twinScore"] <= 1e-6 for r in sub),
            twinFP=sum(r["twinFP"] for r in sub),
        )
    return out, records


if __name__ == "__main__":
    source = HERE.parent / "Ciclos492/Evaluacion496.jsonl"
    summary, records = audit(list(map(json.loads, source.read_text().splitlines())))
    with (HERE / "Errores499.csv").open("w", newline="") as f:
        dst = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        dst.writeheader()
        dst.writerows(records)
    (HERE / "Errores499.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(summary)
