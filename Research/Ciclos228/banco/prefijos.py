"""Dónde se distingue físicamente cada recuperación de su detención emparejada."""

import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BANK = HERE.parents[2] / "build/ciclos228/banco/estres"
CLOSE = 0.625 + 0.25 * np.arange(38)


def get(f):
    return json.loads(f.read_text())


def write(f, data):
    if f.exists():
        assert get(f) == data
    else:
        temp = f.with_suffix(".part")
        temp.write_text(json.dumps(data, indent=1, allow_nan=False) + "\n")
        temp.replace(f)


def wait_for(cond):
    deadline = time.monotonic() + 7200
    while not cond():
        assert time.monotonic() < deadline
        time.sleep(3)


def first_observation(a, b, origin):
    t = np.flatnonzero(np.any(a != b, axis=tuple(range(1, a.ndim))))
    return float(CLOSE[t[0]] + origin) if t.size else np.inf


def summarize(pair):
    aligned = [r for r in pair if "sensor" in r]
    out = {
        "pairs": len(pair),
        "missing": sum(r["missing"] for r in pair),
        "aligned": len(aligned),
    }
    for key, rows in [("pixel", pair), ("sensor", aligned), ("features66", aligned)]:
        delay = np.array([r[key] - r["target"] for r in rows])
        finite = delay[np.isfinite(delay)]
        out[key] = {
            "n": len(rows),
            "identicalAtT90": int(np.sum(delay > 1e-8)),
            "identicalAfter250ms": int(np.sum(delay > 0.25000001)),
            "identicalAfter500ms": int(np.sum(delay > 0.50000001)),
            "neverDifferent": int(np.sum(~np.isfinite(delay))),
            "medianDelaySeconds": float(np.median(finite)) if len(finite) else None,
        }
        if key != "pixel":
            out[key]["differentBeforePixels"] = sum(
                r[key] <= r["pixel"] + 1e-8 and np.isfinite(r[key]).item() for r in rows
            )
    return out


def main():
    assert __debug__
    wait_for(lambda: (BANK / "ready.json").is_file())
    rows = get(BANK / "reto.json")
    report = [get(BANK / "audit" / f"{r['seed']}.json") for r in rows[::8]]
    assert len(rows) == 768 and len(report) == 96
    write(BANK / "intervencion.json", {"hands": 96, "videos": 768, "details": report})
    wait_for(lambda: (BANK / "x.npy").is_file())
    records = get(BANK / "registros.json")
    assert [r["key"] for r in rows] == [r["key"] for r in records]
    x = np.load(BANK / "x.npy")[:, :, 178:]
    pairs = []
    for i in range(0, 768, 2):
        p, q = rows[i : i + 2]
        a, b = records[i : i + 2]
        frame = report[i // 8]["firstDifference"]["perfusion"][(i // 2) % 4]
        assert p["seed"] == q["seed"] == report[i // 8]["seed"]
        assert p["paired82"] == q["key"] and q["T"] is None
        r = {
            "target": p["start"] + p["T"],
            "pixel": frame / 30 if frame < round(p["start"] * 30) + 301 else np.inf,
            "missing": a["idx"] is None or b["idx"] is None,
            "arm": p["arm90"],
        }
        if not r["missing"] and a["onset"] == b["onset"]:
            r["features66"] = first_observation(x[a["idx"]], x[b["idx"]], a["onset"])
            central = []
            for obs in (a, b):
                with np.load(BANK / "raw" / (obs["key"] + ".npz")) as raw:
                    central.append(raw["x"][1:, :13, :3])
            r["sensor"] = first_observation(*central, a["onset"])
        pairs.append(r)
    out = {"all": summarize(pairs)}
    for arm in sorted({r["arm"] for r in pairs}):
        out[arm] = summarize([r for r in pairs if r["arm"] == arm])
    write(HERE / "Prefijos.json", out)


if __name__ == "__main__":
    main()
