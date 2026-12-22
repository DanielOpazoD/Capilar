"""Localizar la primera diferencia observada de cada pareja física, sin emitir un T90."""

import csv
import io
from pathlib import Path

import numpy as np
from atlas80 import GRID
from datos186 import transform
from prefijos import CLOSE, get, write

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "build/ciclos252"
WIDTH = {"173": 10, "deriva": 4, "estres": 8}
STARTS = {"173": (0, 2), "deriva": (0, 2), "estres": (0, 2, 4, 6)}
CUTS = (0.0, 0.25, 0.5, 1.0)
TOL = 1e-8


def first(mask):
    ids = np.flatnonzero(mask)
    return int(ids[0]) if ids.size else None


def changed(a, b):
    assert a.shape == b.shape and a.ndim >= 2
    return first((a != b).reshape(len(a), -1).any(1))


def sustained(z, threshold):
    # Exigir dos ventanas seguidas del mismo signo. Solo la segunda confirma.
    valid = abs(z) > threshold
    i = first(valid[1:] & valid[:-1] & (z[1:] * z[:-1] > 0))
    return i + 1 if i is not None else None


def window_stats(a, b, ax, bx, af, bf, offset):
    assert a.shape == b.shape == (39, 150, 4)
    assert ax.shape == bx.shape == (38, 192) and af.shape == bf.shape == (38, 92)

    def clock(i):
        return None if i is None else float(offset + CLOSE[i])

    aa = a[1:, :, :3].astype(float)
    bb = b[1:, :, :3].astype(float)
    u, v = aa[:, :127], bb[:, :127]
    i = changed(u, v)

    def gr(values):
        return np.median(values[:, :, 1] - values[:, :, 0], axis=1)

    z = gr(u) - gr(v)
    fields = {
        "restEqual": bool(np.array_equal(a[0], b[0])),
        "tissueWindow": i,
        "tissueSeconds": clock(i),
        "coreSeconds": clock(changed(u[:, :13], v[:, :13])),
        "haloSeconds": clock(changed(aa[:, 127:135], bb[:, 127:135])),
        "shaftSeconds": clock(changed(aa[:, 135:], bb[:, 135:])),
        "qualitySeconds": clock(changed(a[1:, :, 3], b[1:, :, 3])),
        "atlasSeconds": clock(changed(ax, bx)),
        "featuresSeconds": clock(changed(af, bf)),
        "persistent01Seconds": clock(sustained(z, 0.1)),
        "persistent1Seconds": clock(sustained(z, 1.0)),
    }
    if i is not None:
        delta = u[i] - v[i]
        spot, channel = map(int, np.unravel_index(abs(delta).argmax(), delta.shape))
        fields.update(
            point=spot,
            x=float(GRID[spot, 0]),
            y=float(GRID[spot, 1]),
            changedPoints=int((delta != 0).any(axis=1).sum()),
            channel="RGB"[channel],
            deltaRGB=float(delta[spot, channel]),
        )
    return fields


def first_pixel(name, negative, report):
    if name == "173":
        assert negative["protectedFrames82"] == negative["fork"]
        return negative["firstDifference82"]
    if name == "deriva":
        return negative["firstPerfusionDifference168"]
    assert report["protectedFrames"]["perfusion"] == negative["fork"]
    return report["firstDifference"]["perfusion"][negative["index82"] // 2]


def load_raw(folder, row):
    with np.load(folder / "raw" / (row["key"] + ".npz"), allow_pickle=False) as data:
        assert data["digest"].item() == row["sha"]
        return data["x"]


def records(home, name):
    bank = home / "banco"
    folder = bank / name
    rr = get(folder / "Lecturas.json")
    groups = ("prueba", "testigo") if name == "173" else ("reto",)
    clips = [r for label in groups for r in get(folder / f"{label}.json")]
    assert [r["key"] for r in rr] == [r["key"] for r in clips]
    with np.load(home / f"previo{name}.npz") as f:
        assert [r["key"] for r in rr if r["idx"] is not None] == f["keys"].tolist()
        atlas = f["atlas"]
    features = transform(atlas)
    with np.load(bank / "luz" / f"{name}.npz") as labels:
        assert labels["keys"].tolist() == [r["key"] for r in clips]
        canonical = labels["canonical"]
        rgb = labels["rgbCanonical"]
    for block in range(0, len(clips), WIDTH[name]):
        seed = clips[block]["seed"]
        report = get(folder / "audit" / f"{seed}.json") if name == "estres" else None
        images = get(folder / "pixeles" / f"{seed}.json")
        assert len(images) == len(STARTS[name])
        for slot, image in zip(STARTS[name], images, strict=True):
            j = block + slot
            a, b = clips[j : j + 2]
            r, s = rr[j : j + 2]
            assert (
                a["seed"] == b["seed"] == seed and a["T"] is not None and b["T"] is None
            )
            assert (
                b["paired82"] == a["key"]
                and b["mode"] in ("suave", "brusca")
                and b["ceiling"] > 0.1
            )
            assert a["start"] == b["start"] and a["fps"] == b["fps"] == 30
            assert (
                a["index82"] == r["slot"] == slot
                and b["index82"] == s["slot"] == slot + 1
            )
            start = a["start"]
            length = round(start * 30) + 301
            pixel = first_pixel(name, b, report)
            assert b["fork"] <= pixel <= length and image["frame"] == pixel
            assert image["files"] == [a["sha"], b["sha"]]
            assert (pixel < length) == ("changedPixels" in image["info"])
            assert a["sha"] != b["sha"] or pixel == length
            light = changed(rgb[j], rgb[j + 1])
            row = {
                "group": name,
                "seed": seed,
                "slot": slot,
                "control": slot + 1,
                "contrast": "alto" if a["tissue81"] > 1 else "base",
                "intervention": a.get(
                    "arm90", "deriva" if name == "deriva" and slot == 2 else "limpio"
                ),
                "gloved": a["glove"],
                "camera": a["camera81"],
                "crf": a["crf"],
                "stop": b["mode"],
                "limit": 1 - b["ceiling"],
                "maxOnGrid": float(1.0 - float(np.min(canonical[j + 1]))),
                "start": start,
                "t90": a["T"],
                "forkFrame": b["fork"],
                "forkSeconds": b["fork"] / 30 - start,
                "canonicalSeconds": None
                if light is None
                else float(CLOSE[light] - 0.125),
                "pixelFrame": pixel if pixel < length else None,
                "pixelSeconds": pixel / 30 - start if pixel < length else None,
                "sameFile": a["sha"] == b["sha"],
                "status": "ok",
                "positiveOnset": r["onset"] if r["idx"] is not None else None,
                "controlOnset": s["onset"] if s["idx"] is not None else None,
            }
            row.update(image["info"])
            assert row["limit"] < 0.90 and row["maxOnGrid"] < 0.90
            if r["idx"] is None or s["idx"] is None:
                row["status"] = "sin perfil"
            elif r["onset"] != s["onset"]:
                row["status"] = "origen distinto"
            else:
                i, k = r["idx"], s["idx"]
                row.update(
                    window_stats(
                        load_raw(folder, a),
                        load_raw(folder, b),
                        atlas[i],
                        atlas[k],
                        features[i],
                        features[k],
                        r["onset"] - start,
                    )
                )
            yield row


def compare_at(rows, column, cut, end):
    eligible = [r for r in rows if r["t90"] + cut <= end(r) + TOL]
    ties = sum(r[column] is None or r[column] > r["t90"] + cut + TOL for r in eligible)
    return {"comparable": len(eligible), "stillEqual": ties}


def summarize(rows):
    good = [r for r in rows if r["status"] == "ok"]
    summary = {
        "pairs": len(rows),
        "hands": len({r["seed"] for r in rows}),
        "aligned": len(good),
        "missing": sum(r["status"] == "sin perfil" for r in rows),
        "onsetMismatch": sum(r["status"] == "origen distinto" for r in rows),
        "identicalFiles": sum(r["sameFile"] for r in rows),
        "changedRest": sum(not r["restEqual"] for r in good),
        "differentInOnePixelOnlyAtFirst": sum(
            r.get("changedPixels") == 1 for r in rows
        ),
        "tissueFirstByDenseOnly": sum(
            r["tissueSeconds"] is not None
            and (
                r["coreSeconds"] is None or r["tissueSeconds"] < r["coreSeconds"] - TOL
            )
            for r in good
        ),
    }
    for label, source in [
        ("pixel", rows),
        ("tissue", good),
        ("atlas", good),
        ("features", good),
    ]:
        field = label + "Seconds"

        def end(row, key=label):
            if key == "pixel":
                return 10.0
            return min(10.0, row["positiveOnset"] - row["start"] + CLOSE[-1])

        diff = [r[field] - r["t90"] for r in source if r[field] is not None]
        summary[label] = {
            "neverDifferent": len(source) - len(diff),
            "medianDelayIfDifferent": float(np.median(diff)) if diff else None,
            "earlierThanPixels": sum(
                r[field] is not None
                and (r["pixelSeconds"] is None or r[field] < r["pixelSeconds"] - TOL)
                for r in source
            ),
            "at": {str(cut): compare_at(source, field, cut, end) for cut in CUTS},
        }

    def final(row):
        return min(10.0, row["positiveOnset"] - row["start"] + CLOSE[-1])

    for label in ("persistent01", "persistent1"):
        summary[label] = {}
        for cut in CUTS:
            counts = compare_at(good, label + "Seconds", cut, final)
            summary[label][str(cut)] = {
                "comparable": counts["comparable"],
                "sustained": counts["comparable"] - counts["stillEqual"],
            }
    return summary


def study(home, groups, count):
    rows = [r for name in groups for r in records(home, name)]
    assert len(rows) == count
    views = {
        "all": rows,
        "6to8": [r for r in rows if 6 <= r["t90"] < 8],
        "limit88to90": [r for r in rows if r["limit"] >= 0.88],
        "limit89to90": [r for r in rows if r["limit"] >= 0.89],
        "actual88to90": [r for r in rows if r["maxOnGrid"] >= 0.88],
        "actual89to90": [r for r in rows if r["maxOnGrid"] >= 0.89],
        **{k: [r for r in rows if r["group"] == k] for k in groups},
    }
    for key in ("base", "alto"):
        views["slow_" + key] = [r for r in views["6to8"] if r["contrast"] == key]
    return rows, {k: summarize(v) for k, v in views.items()}


def save(rows, title):
    text = io.StringIO()
    fields = dict.fromkeys(k for r in rows for k in r)
    csvout = csv.DictWriter(text, fieldnames=list(fields), lineterminator="\n")
    csvout.writeheader()
    csvout.writerows(rows)
    path = HERE / f"{title}.csv"
    if path.exists():
        assert path.read_text() == text.getvalue()
    else:
        path.write_text(text.getvalue())


if __name__ == "__main__":
    assert __debug__
    primary, report = study(ROOT, WIDTH, 672)
    extra, confirmation = study(ROOT / "confirmacion", ["estres"], 192)
    save(primary, "Gemelos257")
    save(extra, "GemelosConfirmacion")
    write(HERE / "Divergencias.json", {"primary": report, "confirmation": confirmation})
