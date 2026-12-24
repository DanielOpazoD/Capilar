"""Diagnóstico retrospectivo de desarrollo. Solo lee Evaluacion490.jsonl."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, median

from metricas448 import mark
from ventanas492 import DELAYS, HORIZON, predict

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "Ciclos486" / "Evaluacion490.jsonl"


def decision(r, t):
    if t is None or not r["valid"]:
        return None
    return dict(
        t=t if t < 8 else None, side=1 if t >= 8 else -1, at=r["origin"] + HORIZON
    )


def measure(r):
    w = predict(r)
    r["windows492"] = w
    # Contraste de diagnóstico. Los dos relojes deben apoyar el evento y el
    # final. Se evalúa después cuánto cambia al exigir corroboración óptica.
    net = all(
        r[k]["event"] >= 0.8 and r[k]["end"] >= 0.7 for k in ("clock", "boundary")
    )
    r["network"] = decision(r, w["forecast"]) if net else None
    r["candidate"] = decision(r, w["candidate"])
    r["anyWindow"] = r["candidate"] if w["firstPassAt"] is not None else None
    r["confirmed"] = decision(r, w["time"])
    r["proposed"] = r["489T"] or r["confirmed"]
    r["vetoed"] = None if w["veto"] else r["489T"]
    r["sameCasesClock"] = decision(r, w["forecast"]) if r["confirmed"] else None
    return r


def metrics(rows, key):
    counts = Counter()
    for r in rows:
        counts.update(mark(r, r[key]))
    return {
        k: counts[k]
        for k in [
            "positive",
            "control",
            "fp",
            "early",
            "wrong",
            "point",
            "hit",
            "correctLong",
            "useful",
        ]
    } | dict(
        available=sum(bool(r["T"]) and r[key] is not None for r in rows),
        abstain=sum(bool(r["T"]) and r[key] is None for r in rows),
        hands=len({r["seed"] for r in rows if r["T"] and r[key] is not None}),
        mae=counts["error"] / counts["point"] if counts["point"] else None,
    )


def timing(cases, field):
    errors = [r["windows492"][field] - r["T"] for r in cases]
    absolute = [abs(e) for e in errors]
    return dict(
        n=len(errors),
        mae=mean(absolute),
        median=median(absolute),
        bias=mean(errors),
        hits=sum(a < 0.5 - 1e-9 for a in absolute),
        wrong=sum((r["windows492"][field] >= 8) != (r["T"] >= 8) for r in cases),
    )


def contrast(rows):
    # Mantener la selección fija al comparar tiempos hipotéticos, incluidos ≥8.
    confirmed = [r for r in rows if r["T"] and r["confirmed"]]
    common = (
        {k: timing(confirmed, k) for k in ("candidate", "forecast")}
        if confirmed
        else {}
    )
    return dict(
        common=common,
        **{
            key: metrics(rows, key)
            for key in (
                "network",
                "candidate",
                "anyWindow",
                "confirmed",
                "sameCasesClock",
                "489T",
                "490",
                "proposed",
                "vetoed",
            )
        },
    )


def windows(rows):
    result = {}
    for duration in DELAYS:
        groups = {}
        for category in ("llega", "detenida", "nula"):
            g = [r["windows492"] for r in rows if r["case"] == category]
            available = [w for s in g for w in s["windows"] if w["delay"] == duration]
            groups[category] = dict(
                cases=len(g),
                candidate=len(available),
                observable=sum(w["through"] is not None for w in available),
                raw=sum(w["ok"] for w in available),
                earliest=sum(s["delay"] == duration for s in g),
                cumulative=sum(
                    s["delay"] is not None and s["delay"] <= duration for s in g
                ),
                reason=dict(Counter(w["reason"] for w in available)),
            )
        result[str(duration)] = groups
    return result


def describe(r):
    w = r["windows492"]
    return dict(
        seed=r["seed"],
        crf=r["crf"],
        case=r["case"],
        T=r["T"],
        **{
            k: w[k]
            for k in (
                "candidate",
                "forecast",
                "delay",
                "confirmedAt",
                "firstPassAt",
                "time",
                "score",
                "veto",
                "flat",
                "reason",
            )
        },
    )


def report(rows):
    bands = [r for r in rows if r["T"] and 7.5 <= r["T"] <= 8.5]
    return dict(
        source=SOURCE.name,
        sha256=sha256(SOURCE.read_bytes()).hexdigest(),
        files=len(rows),
        hands=len({r["seed"] for r in rows}),
        all=contrast(rows),
        band=contrast(bands),
        windows=windows(rows),
        causes={
            kind: dict(
                Counter(r["windows492"]["reason"] for r in rows if r["case"] == kind)
            )
            for kind in ("llega", "detenida", "nula")
        },
        bySeries={
            tag: metrics([r for r in rows if r["tag"] == tag], "confirmed")
            for tag in sorted({r["tag"] for r in rows})
        },
        byCompression={
            str(crf): metrics([r for r in rows if r["crf"] == crf], "confirmed")
            for crf in sorted({r["crf"] for r in rows})
        },
        earlierFalse=[describe(r) for r in rows if mark(r, r["489T"])["fp"]],
        additional=[describe(r) for r in rows if r["confirmed"] and not r["489T"]],
        wrong=[describe(r) for r in rows if mark(r, r["confirmed"])["wrong"]],
        false=[describe(r) for r in rows if mark(r, r["confirmed"])["fp"]],
    )


def main():
    if not __debug__:
        raise ValueError("Se requieren aserciones activas")
    with SOURCE.open() as f:
        rows = [measure(json.loads(line)) for line in f]
    assert len(rows) == 864 and len({r["seed"] for r in rows}) == 96
    assert all(
        s["time"] is None
        or (
            s["time"] == s["candidate"]
            and s["confirmedAt"] == s["candidate"] + s["delay"]
            and s["confirmedAt"] <= s["firstFrameAt"] + 1e-9 <= s["readAt"] + 1e-9
        )
        for s in (r["windows492"] for r in rows)
    )
    data = report(rows)
    (HERE / "Resultados492.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )
    print(json.dumps(data["all"], ensure_ascii=False))


if __name__ == "__main__":
    main()
