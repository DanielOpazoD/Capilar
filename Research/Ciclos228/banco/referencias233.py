"""Comparar las dos referencias del atlas por intervenciones sin puntuar lectores."""

import numpy as np

from prefijos import BANK, CLOSE, HERE, get, write
from prefijos233 import AXES

REGIONS = {
    "tissue127": slice(0, 127),
    "ring8": slice(127, 135),
    "shaft15": slice(135, 150),
}
THRESHOLDS = (0.1, 1.0)


def color(x):
    # Mediana sobre el conjunto de puntos de la región, por ventana.
    return np.median(x[..., 1] - x[..., 0], axis=-1)


def consecutive(trace):
    # Mayor magnitud sostenida con el mismo signo entre dos cierres contiguos.
    a, b = trace[:-1], trace[1:]
    return float(np.where(a * b > 0, np.minimum(abs(a), abs(b)), 0).max(initial=0))


def compare(a, b, seconds, relative_time=0.0):
    assert a.shape == b.shape == (39, 150, 4)
    assert np.isfinite(a).all() and np.isfinite(b).all()
    valid = CLOSE <= seconds + 1e-8
    before = CLOSE <= relative_time + 1e-8
    result = {}
    for key, sl in REGIONS.items():
        x, y = a[:, sl, :3], b[:, sl, :3]
        delta = np.any(x != y, axis=(1, 2))
        contrast = (color(x) - color(y))[1:][valid]
        result[key] = {
            "anyRGB": bool(delta[1:][valid].any()),
            "restDifferent": bool(delta[0]),
            "beforePixels": bool(delta[1:][before & valid].any()),
            "sustained": consecutive(contrast),
        }
    return result


def summary(pairs):
    result = {"n": len(pairs)}
    for key in REGIONS:
        rows = [pair[key] for pair in pairs]
        x = np.array([r["sustained"] for r in rows])
        result[key] = dict(
            **{
                k: sum(r[k] for r in rows)
                for k in ("anyRGB", "restDifferent", "beforePixels")
            },
            medianSustained=float(np.median(x)) if rows else None,
            above={str(cut): int((x > cut).sum()) for cut in THRESHOLDS},
        )
    result["externalRGB"] = sum(
        r["ring8"]["anyRGB"] or r["shaft15"]["anyRGB"] for r in pairs
    )
    result["paired"] = {}
    for cut in THRESHOLDS:
        ring = np.array([r["ring8"]["sustained"] for r in pairs]) > cut
        shaft = np.array([r["shaft15"]["sustained"] for r in pairs]) > cut
        result["paired"][str(cut)] = {
            "ringOnly": int((ring & ~shaft).sum()),
            "shaftOnly": int((shaft & ~ring).sum()),
            "both": int((ring & shaft).sum()),
            "neither": int((~ring & ~shaft).sum()),
        }
    return result


def read(row):
    with np.load(BANK / "raw" / (row["key"] + ".npz"), allow_pickle=False) as f:
        assert f["digest"].item() == row["sha"]
        return f["x"].astype(np.float64)


def study():
    rows = get(BANK / "registros.json")
    clips = get(BANK / "reto.json")
    controls = get(BANK / "intervencion.json")["details"]
    assert len(rows) == len(clips) == 768 and len(controls) == 96
    assert [r["key"] for r in rows] == [r["key"] for r in clips]
    output = {}
    for axis, pairs in AXES.items():
        missing = misaligned = 0
        full = []
        timing = {k: [] for k in (0, 0.25, 0.5)}
        arms = {}
        for i, report in enumerate(controls):
            for p, (l, r) in enumerate(pairs):
                j, k = 8 * i + l, 8 * i + r
                a, b = rows[j], rows[k]
                assert a["seed"] == b["seed"] == report["seed"]
                if a["idx"] is None or b["idx"] is None:
                    missing += 1
                    continue
                if a["onset"] != b["onset"]:
                    misaligned += 1
                    continue
                left, right = read(clips[j]), read(clips[k])
                first = report["firstDifference"][axis][p] / 30 - a["onset"]
                entry = compare(left, right, CLOSE[-1], first)
                full.append(entry)
                if axis == "perfusion":
                    assert a["T"] and b["T"] is None
                    arms.setdefault(clips[j]["arm90"], []).append(entry)
                    at = a["T"] + a["start"] - a["onset"]
                    for delay, records in timing.items():
                        records.append(compare(left, right, at + delay, first))
        assert len(full) + missing + misaligned == 384
        out = {
            "missing": missing,
            "differentOnset": misaligned,
            "available": summary(full),
        }
        if axis == "perfusion":
            out["arms"] = {arm: summary(rr) for arm, rr in arms.items()}
            out["delay"] = {str(t): summary(v) for t, v in timing.items()}
            previous = get(HERE / "Densidad.json")["atSecondsAfterT90"]
            for delay, stats in out["delay"].items():
                other = previous[delay]["differentBySource"]
                assert stats["externalRGB"] == other["references"]
                assert stats["tissue127"]["anyRGB"] == other["rgb127"]
        prior = get(HERE / "Adelantos.json")[axis]
        assert prior["prematureRGB127"] == out["available"]["tissue127"]["beforePixels"]
        assert (
            prior["restDifferentRGB127"]
            == out["available"]["tissue127"]["restDifferent"]
        )
        output[axis] = out
    write(HERE / "Referencias.json", output)
    return output


if __name__ == "__main__":
    assert __debug__
    for name, report in study().items():
        print(name, report["available"]["n"], "pares alineados")
