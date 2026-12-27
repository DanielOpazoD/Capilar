"""Atribuir cada empate al primer eslabón de la observación donde faltan diferencias."""

import csv
import io
import math
from collections import Counter
from pathlib import Path

from prefijos import CLOSE, get, write

HERE = Path(__file__).resolve().parent
TOL = 1e-8
CUTS = (0.0, 0.25, 0.5, 1.0)
STAGES = (
    "latent",
    "rgb",
    "codec",
    "unavailable",
    "features",
    "transient",
    "persistent",
)
CENSOR = "pastHorizon"


def key(row):
    return row["group"], int(row["seed"]), int(row["slot"])


def frame_limit(start, deadline):
    return math.floor((start + deadline + TOL) * 30)


def classify(row, replay, delay):
    deadline = float(row["t90"]) + delay
    if deadline > 10 + TOL:
        return CENSOR
    start = float(row["start"])
    frame = frame_limit(start, deadline)
    different = row["pixelFrame"] != "" and int(row["pixelFrame"]) <= frame
    if not different:
        assert replay is not None
        fork = int(row["forkFrame"])
        rgb = int(replay["firstRGB"])
        assert fork <= rgb <= int(replay["firstDecoded"])
        if fork > frame:
            return "latent"
        return "rgb" if rgb > frame else "codec"
    if row["status"] != "ok":
        return "unavailable"
    end = float(row["positiveOnset"]) - start + CLOSE[-1]
    if deadline > end + TOL:
        return "unavailable"
    if not row["featuresSeconds"] or float(row["featuresSeconds"]) > deadline + TOL:
        return "features"
    if (
        not row["persistent01Seconds"]
        or float(row["persistent01Seconds"]) > deadline + TOL
    ):
        return "transient"
    return "persistent"


def summarize(rows):
    report = {"pairs": len(rows), "hands": len({r["seed"] for r in rows}), "at": {}}
    for delay in CUTS:
        counts = Counter(r["at"][delay] for r in rows)
        assert sum(counts[k] for k in (*STAGES, CENSOR)) == len(rows)
        report["at"][str(delay)] = {k: counts[k] for k in (*STAGES, CENSOR)}
    return report


def study(source, annotations, expected):
    observations = []
    originals = {}
    for row in source:
        pair = key(row)
        assert pair not in originals
        originals[pair] = row
        replay = annotations.get(pair)
        if replay is not None:
            assert int(replay["firstDecoded"]) > int(replay["t90Frame"])
        observation = {
            "group": row["group"],
            "seed": pair[1],
            "slot": pair[2],
            "t90": float(row["t90"]),
            "maxOnGrid": float(row["maxOnGrid"]),
            "at": {cut: classify(row, replay, cut) for cut in CUTS},
        }
        observations.append(observation)
    assert set(annotations) == {
        key(r) for r in observations if r["at"][0.0] in STAGES[:3]
    }
    views = {
        "all": observations,
        "6to8": [r for r in observations if 6 <= r["t90"] < 8],
        "actual89to90": [r for r in observations if r["maxOnGrid"] >= 0.89],
    }
    reports = {name: summarize(view) for name, view in views.items()}
    for name, report in reports.items():
        existing = expected[name]
        assert (
            report["pairs"] == existing["pairs"]
            and report["hands"] == existing["hands"]
        )
        items = [originals[key(r)] for r in views[name]]
        for label, counts in report["at"].items():
            frame = existing["pixel"]["at"][label]
            assert frame["comparable"] + counts[CENSOR] == report["pairs"]
            assert frame["stillEqual"] == sum(counts[k] for k in STAGES[:3])
            # Las señales posteriores se computan retrospectivamente. Verificar
            # solo sobre pares con píxeles distintos y tiempo disponible.
            delta = float(label)
            unseparated = sum(
                r["status"] == "ok"
                and float(r["t90"]) + delta
                <= min(10, float(r["positiveOnset"]) - float(r["start"]) + CLOSE[-1])
                + TOL
                and (
                    not r["pixelSeconds"]
                    or float(r["pixelSeconds"]) > float(r["t90"]) + delta + TOL
                )
                for r in items
            )
            features = existing["features"]["at"][label]
            assert features["comparable"] == unseparated + sum(
                counts[k] for k in STAGES[4:]
            )
            if existing["features"]["earlierThanPixels"] == 0:
                assert features["stillEqual"] == unseparated + counts["features"]
    return observations, reports


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def main(folder):
    table = folder / "Compresion.csv"
    replay = read(table) if table.is_file() else []
    expected = get(folder / "Divergencias.json")
    summary = {}
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(
        [
            "bank",
            "group",
            "seed",
            "slot",
            "t90",
            "maxOnGrid",
            *[f"after{int(1000 * t)}ms" for t in CUTS],
        ]
    )
    for bank, name in [
        ("primary", "Gemelos275.csv"),
        ("confirmation", "GemelosConfirmacion.csv"),
    ]:
        subset = [r for r in replay if r["bank"] == bank]
        linked = {key(r): r for r in subset}
        assert len(linked) == len(subset)
        rows, summary[bank] = study(read(folder / name), linked, expected[bank])
        for r in rows:
            writer.writerow(
                [bank, *key(r), r["t90"], r["maxOnGrid"], *[r["at"][d] for d in CUTS]]
            )
    path = folder / "Etapas.csv"
    if path.exists():
        assert text.getvalue() == path.read_text()
    else:
        path.write_text(text.getvalue())
    write(folder / "Etapas.json", summary)


if __name__ == "__main__":
    assert __debug__
    main(HERE)
