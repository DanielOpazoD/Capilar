"""Integrar el ensayo de compresión y las perturbaciones tardías sin leer resultados del candidato."""

import csv
import io
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from gemelos257 import CLOSE, TOL, get, load_raw, write

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[2] / "build/ciclos264"
ARTS = {
    "173": (10, 2, 3, [(8, 3, "highlight"), (9, 3, "chromatic")]),
    "deriva": (4, 0, 1, [(2, 0, "driftCross"), (3, 1, "driftStop")]),
}


def pairs(mask):
    return mask[1:] & mask[:-1]


def event(period, delta, comparison=None):
    if not pairs(period).any():
        return None
    hit = pairs(period & (np.abs(delta) > 0.1)) & (delta[:-1] * delta[1:] > 0)
    if comparison is None:
        return bool(hit.any())
    hit &= pairs((abs(comparison) > 0.1) & (comparison * delta > 0))
    return [bool(hit.any()), bool((hit & pairs(abs(delta) >= abs(comparison))).any())]


def valid_closes(times, start, end):
    return (times - 0.25 >= start - TOL) & (times <= min(end, 10) + TOL)


def spatial(values):
    x = values[1:, :127, :3].astype(float)
    return np.median(x[:, :, 1] - x[:, :, 0], axis=1)


def summarize_artifacts(rows):
    active = [r["during"] for r in rows if r.get("during") is not None]
    after = [r["after"] for r in rows if r.get("after") is not None]
    return {
        "hands": len(rows),
        "status": dict(Counter(r["status"] for r in rows)),
        "atLeastTwoActive": len(active),
        "sameDirection": sum(a[0] for a in active),
        "sameDirectionAndAtLeastAsLarge": sum(a[1] for a in active),
        "atLeastTwoAfter": len(after),
        "persistentAfter": sum(after),
        "artifactStartMinusT90Median": float(np.median([r["delay"] for r in rows])),
        "firstPixelAfterT90": sum(r["pixelsAfter"] for r in rows),
        "firstPixelNever": sum(r["pixelsNever"] for r in rows),
    }


def artifacts(root):
    results = {}
    for group, (n, p, q, kinds) in ARTS.items():
        folder = root / "banco" / group
        docs = ("prueba", "testigo") if group == "173" else ("reto",)
        clips = [r for name in docs for r in get(folder / (name + ".json"))]
        rr = get(folder / "Lecturas.json")
        assert [r["key"] for r in clips] == [r["key"] for r in rr]
        with np.load(folder.parent / "luz" / f"{group}.npz") as latents:
            assert latents["keys"].tolist() == [r["key"] for r in clips]
            for field in ("canonical", "rgbCanonical"):
                data = latents[field]
                for a, b, _ in kinds:
                    np.testing.assert_array_equal(data[a::n], data[b::n])
        for a, b, label in kinds:
            rows = []
            for i in range(0, len(clips), n):
                pos, neg, art, ref = [clips[i + j] for j in (p, q, a, b)]
                assert (
                    pos["T"] is not None and neg["T"] is None and art["T"] == ref["T"]
                )
                assert art["seed"] == ref["seed"] == pos["seed"] == neg["seed"]
                assert art["firstDifference82"] >= art["protectedFrames82"]
                begin = art["artifactStart82"]
                end = begin + art["artifactDuration82"]
                frame = art["firstDifference82"]
                length = round(art["start"] * 30) + 301
                row = {
                    "delay": begin - pos["T"],
                    "status": "ok",
                    "pixelsAfter": frame < length
                    and frame / 30 - art["start"] > pos["T"] + TOL,
                    "pixelsNever": frame == length,
                }
                rows.append(row)
                subset = [rr[i + j] for j in (p, q, a)]
                if any(x["idx"] is None for x in subset):
                    row["status"] = "missing"
                    continue
                if len({x["onset"] for x in subset}) != 1:
                    row["status"] = "clock"
                    continue
                times = CLOSE + subset[0]["onset"] - pos["start"]
                u, v, z = [spatial(load_raw(folder, item)) for item in [pos, neg, art]]
                effect = z - (u if b == p else v)
                row["during"] = event(valid_closes(times, begin, end), effect, u - v)
                row["after"] = event(valid_closes(times, end, end + 1), effect)
            assert len(rows) == (96 if group == "173" else 48)
            results[label] = summarize_artifacts(rows)
    return results


def selected(row):
    return (
        not row["pixelSeconds"] or float(row["pixelSeconds"]) > float(row["t90"]) + TOL
    )


def replay(rows, bank):
    records = {}
    for group in sorted({r["group"] for r in rows}):
        for path in sorted((bank / group / "rgb269").glob("*.json")):
            for r in get(path):
                key = (group, r["seed"], r["slot"])
                assert key not in records
                records[key] = r
    result = []
    for row in rows:
        if not selected(row):
            continue
        key = (row["group"], int(row["seed"]), int(row["slot"]))
        r = records.pop(key)
        assert r["firstDecoded"] == int(row["pixelFrame"] or r["frames"])
        assert r["crf"] == int(row["crf"]) and r["firstDecoded"] > r["t90Frame"]
        assert r["firstRGB"] <= r["firstDecoded"]
        assert r["t90Frame"] == int(
            np.floor((float(row["start"]) + float(row["t90"])) * 30 + 1e-7)
        )
        assert (r["differentPixelsAtT90"] == 0) or r["firstRGB"] <= r["t90Frame"]
        group, seed, slot = key
        specs = get(bank / group / "pixeles" / f"{seed}.json")[slot // 2]
        assert r["hashes"] == specs["files"]
        fields = {
            "group": group,
            "seed": seed,
            "slot": slot,
            "contrast": row["contrast"],
            "arm": row["intervention"],
            "maxOnGrid": float(row["maxOnGrid"]),
        }
        result.append(
            {
                **fields,
                **{k: v for k, v in r.items() if k not in ("hashes", "firstByCRF")},
                "crf14": r["firstByCRF"]["14"],
                "crf27": r["firstByCRF"]["27"],
            }
        )
    assert not records
    return result


def summary(rows):
    yes = lambda field: sum(r[field] <= r["t90Frame"] for r in rows)
    return {
        "pairs": len(rows),
        "hands": len({r["seed"] for r in rows}),
        "inputDifferentByT90": yes("firstRGB"),
        "inputDifferentOnFrame": sum(r["differentPixelsAtT90"] > 0 for r in rows),
        "inputPixelsMedian": float(np.median([r["differentPixelsAtT90"] for r in rows]))
        if rows
        else None,
        "crf14DifferentByT90": yes("crf14"),
        "crf27DifferentByT90": yes("crf27"),
        "only14": sum(r["crf14"] <= r["t90Frame"] < r["crf27"] for r in rows),
        "only27": sum(r["crf27"] <= r["t90Frame"] < r["crf14"] for r in rows),
        "decodedNever": sum(r["firstDecoded"] == r["frames"] for r in rows),
    }


def compression():
    checks = get(HERE / "Divergencias.json")
    output = {}
    selected_rows = []
    for group, base, source in [
        ("primary", HOME, "Gemelos269.csv"),
        ("confirmation", HOME / "confirmacion", "GemelosConfirmacion.csv"),
    ]:
        with (HERE / source).open() as file:
            rows = list(csv.DictReader(file))
        sample = replay(rows, base / "banco")
        assert len(sample) == checks[group]["all"]["pixel"]["at"]["0.0"]["stillEqual"]
        output[group] = {
            "eligible": len(rows),
            "all": summary(sample),
            "actual89to90": summary([r for r in sample if r["maxOnGrid"] >= 0.89]),
            "contrastBase": summary([r for r in sample if r["contrast"] == "base"]),
            "contrastHigh": summary([r for r in sample if r["contrast"] == "alto"]),
            "stressClean": summary(
                [r for r in sample if r["group"] == "estres" and r["arm"] == "limpio"]
            ),
        }
        selected_rows.extend({"bank": group, **r} for r in sample)
    if selected_rows:
        text = io.StringIO()
        writer = csv.DictWriter(
            text, fieldnames=list(selected_rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(selected_rows)
        path = HERE / "Compresion.csv"
        if path.exists():
            assert path.read_text() == text.getvalue()
        else:
            path.write_text(text.getvalue())
    write(HERE / "Compresion.json", output)


if __name__ == "__main__":
    assert __debug__
    if "--solo-artefactos" not in sys.argv:
        compression()
    write(HERE / "Artefactos.json", artifacts(HOME))
