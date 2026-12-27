"""Repetición posterior exclusivamente numérica. Conservar el examen original."""

import csv
import json
import math
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from banco63 import pool_init

from banco65 import IDS
from datos65 import HERE, ROOT, save
from motor65 import Mechanics
from piel65 import plate


def inversion(r):
    seed = r["seed"]
    cfg, h = plate(r["condition"], seed, "movil", False)
    cam = Mechanics(cfg, h)
    cam.refine = True
    fps = cfg["fps"]
    errors = []
    for k in range(-round(cfg["start"] * fps), 10 * fps + 1):
        t = np.float64(k) / fps
        if t <= -1.6:
            continue
        idx = max(k, round(-1.25 * fps))
        if idx not in cam.cache:
            cam.cache[idx] = cam.inverse(t)
        errors.append((t, cam.cache[idx][-1]))
    corrected = max(e for _, e in errors)
    initial = max([corrected] + [e["before"] for e in cam.events])
    assert math.isclose(initial, r["inverseError"], abs_tol=1.0e-4), (
        seed,
        initial,
        r["inverseError"],
    )
    assert corrected <= initial
    return dict(
        seed=seed,
        initial=initial,
        corrected=corrected,
        release=cfg["release"],
        maxExposed=max(e for t, e in errors if t >= cfg["release"]),
        events=cam.events,
    )


def replay():
    def rows(name):
        with (ROOT / (name + "-lecturas.csv")).open() as file:
            return {r["key"]: r for r in csv.DictReader(file)}

    old = rows("prueba65")
    new = rows("correccion65")
    assert len(new) == 100 and len(old) == 1600
    diff = []
    for key, a in new.items():
        b = old[key]
        assert a["curve"] == b["curve"]
        if a["arm"] != "movil":
            assert a["sha"] == b["sha"]
        for field in ["valid", "fp", "hit", "early", "seconds"]:
            if a[field] != b[field]:
                diff.append(
                    dict(
                        arm=a["arm"],
                        seed=a["seed"],
                        case=a["case"],
                        field=field,
                        before=b[field],
                        after=a[field],
                    )
                )
    return dict(
        tested=len(new),
        mobile=sum(r["arm"] == "movil" for r in new.values()),
        changedVideos=sum(r["sha"] != old[key]["sha"] for key, r in new.items()),
        differences=diff,
    )


def main():
    rows = json.loads((ROOT / "prueba65.json").read_text())
    batch = [r for r in rows if r["case"] == "rapido" and r["arm"] == "movil"]
    assert len(batch) == 80
    with ProcessPoolExecutor(7, initializer=pool_init) as p:
        checks = list(p.map(inversion, batch))
    changed = [r for r in checks if r["events"]]
    assert [r["seed"] for r in changed] == list(IDS["correccion65"])
    result = dict(
        hands=len(checks),
        correctedHands=len(changed),
        initial=max(r["initial"] for r in checks),
        medianBefore=float(np.median([r["initial"] for r in checks])),
        corrected=max(r["corrected"] for r in checks),
        maxAfterExposure=max(r["maxExposed"] for r in checks),
        over=sum(r["corrected"] > 0.12 for r in checks),
        events=sum(len(r["events"]) for r in changed),
        eventsAfterExposure=sum(e["t"] >= r["release"] for r in changed for e in r["events"]),
        changes=changed,
        replay=replay(),
    )
    save(HERE / "Inversion.json", result)
    print({k: v for k, v in result.items() if k != "changes"})


if __name__ == "__main__":
    main()
