"""Explorador local de las decisiones y del déficit óptico de las dos películas."""

import json
from rutas490 import HERE
from metricas490 import mark, band
from verificar490 import MODELS, build as review


def outcome(r, k):
    d = mark(r, r[k])
    if d["fp"]:
        return "f"
    if d["wrong"]:
        return "w"
    if d["correctLong"]:
        return "l"
    if d["hit"]:
        return "h"
    if d["point"]:
        return "m"
    return "a"


def info(r):
    m = r["local"]
    gain = m.get("gain")
    coords = (
        [
            [
                round((i + 1) / 2 + r["origin"] - r["start"], 4),
                round(u * 100 / gain, 4) if u is not None else None,
            ]
            for i, u in enumerate(m["curve"])
        ]
        if gain
        else []
    )
    p = r["490"]
    return dict(
        x=coords,
        t=None if not p else p["t"] if p["side"] == -1 else "≥8",
        why=r["reason"],
        light=m["reason"],
        support=r["stability"]["kept"],
        e=round(r["clock"]["event"], 4),
    )


def register(rows):
    pairs = {(r["seed"], r["crf"]): r for r in rows if r["case"] == "detenida"}
    data = []
    for r in rows:
        d = {
            k: r[k]
            for k in (
                "tag",
                "seed",
                "glove",
                "neighbor",
                "contrast",
                "light",
                "motion",
                "crf",
                "case",
                "T",
            )
        }
        d["y"] = "".join(outcome(r, k) for k in MODELS)
        d["val"] = [r[k]["t"] if r[k] else None for k in MODELS]
        d["band"] = band(r)
        if d["band"]:
            stop = pairs[(r["seed"], r["crf"])]
            d.update(
                yes=info(r),
                no=info(stop),
                same=r["sha"] == stop["sha"],
                limit=stop["limit"],
            )
        data.append(d)
    return data


def build():
    rows = list(
        map(json.loads, (HERE / "Evaluacion490.jsonl").read_text().splitlines())
    )
    html = (
        (HERE / "panel490.template")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(
                register(review(rows)),
                allow_nan=False,
                ensure_ascii=False,
                separators=(",", ":"),
            ),
        )
    )
    (HERE / "Capilar490.html").write_text(html)


if __name__ == "__main__":
    build()
