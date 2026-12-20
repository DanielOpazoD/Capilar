"""Auditar el seguimiento en gemelos con idéntico prefijo, sin leer decisiones."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from time import sleep
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] / "build" / "ciclos108"
BANKS = tuple(str(i) for i in (109, 110, 111, 113)) + ("deriva",)


def profile(root, rec):
    with np.load(root / "raw" / (rec["key"] + ".npz"), allow_pickle=False) as f:
        assert f["digest"].item() == rec["sha"]
        return float(f["start"]), f["x"].astype("f")


def compare(root, clean, perturbed):
    assert clean["seed"] == perturbed["seed"] and clean["fps"] == perturbed["fps"] == 30
    start, x = profile(root, clean)
    other, y = profile(root, perturbed)
    n = perturbed["firstDifference82"]
    assert n >= perturbed["protectedFrames82"]
    event = dict(
        seed=clean["seed"],
        slot=perturbed["index82"],
        withoutPair=int(min(start, other) < 0),
        differentStart=int(start != other),
    )
    if start != other or start < 0:
        return event
    # t0 = inicio estimado. El índice j en 0...37 cubre hasta t0 + 0,625 + j / 4, exclusivo.
    # La comparación se limita a ventanas completas en los dos vídeos.
    end = start + 0.625 + np.arange(38) / 4
    good = end <= n / 30 + 1e-8
    assert x.shape == y.shape == (39, 150, 4) and np.any(good)
    d = np.abs(x - y)
    rgb = d[1:, :, :3]
    window = rgb.max(axis=(1, 2))
    changed = good & (window > 0)
    return dict(
        **event,
        prefixWindows=int(good.sum()),
        unequalWindows=int(changed.sum()),
        restChanged=bool(np.any(d[0, :, :3])),
        prefixChanged=bool(np.any(changed)),
        qualityChanged=bool(np.any(d[1:, :, 3][good])),
        earlyRGB=bool(np.any(changed & (end <= n / 30 - 1 + 1e-8))),
        meanAbsRGB=float(rgb[good].mean()),
        maxRGB=float(window[good].max()),
        coreMaxRGB=float(rgb[good, :13].max()),
        advance=float(n / 30 - end[changed].min()) if np.any(changed) else 0.0,
    )


def audit(k):
    root = ROOT / k
    groups = ("reto",) if k == "deriva" else ("prueba", "testigo")
    result = defaultdict(list)
    for group in groups:
        rows = json.loads((root / (group + ".json")).read_text())
        by_id = {r["key"]: r for r in rows}
        for r in rows:
            if r["artifactStart82"] is None:
                continue
            if group == "reto":
                clean = by_id[r["clean82"]]
                role = "tintPositive" if r["index82"] == 2 else "tintStop"
            else:
                clean = by_id[r["paired82"]]
                role = "glintStop" if r["index82"] == 8 else "tintStop"
            result[role].append(compare(root, clean, r))
    return result


def summarize(items):
    valid = [r for r in items if "prefixWindows" in r]
    out = {"pairs": len(items), "sameStartAvailable": len(valid)}
    for k in (
        "withoutPair",
        "differentStart",
        "prefixWindows",
        "unequalWindows",
        "restChanged",
        "prefixChanged",
        "qualityChanged",
        "earlyRGB",
    ):
        out[k] = sum(r.get(k, 0) for r in items)
    for k in ("maxRGB", "coreMaxRGB", "meanAbsRGB", "advance"):
        vals = [r[k] for r in valid]
        out[k] = [float(t) for t in np.quantile(vals, [0.5, 0.95, 1])] if vals else []
    return out


def main():
    if not __debug__:
        raise RuntimeError("No usar -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wait", action="store_true")
    opt = parser.parse_args()
    data = {}
    for k in BANKS:
        while opt.wait and not (ROOT / k / "ready.json").exists():
            sleep(5)
        details = audit(k)
        data[k] = {g: summarize(rows) for g, rows in details.items()}
        print(k, data[k], flush=True)
    (HERE / "Prefijos.json").write_text(
        json.dumps(data, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
