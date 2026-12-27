"""Separar las contribuciones factoriales en las manos lentas sin estimar tiempos."""

import csv
from collections import Counter
from pathlib import Path

import numpy as np
from gemelos257 import CLOSE, TOL, get, load_raw, sustained, write

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[2] / "build/ciclos258"
ARMS = ("limpio", "luz", "movimiento", "ambos")
CUTS = (0.0, 0.5, 1.0)
NAMES = (
    "cross",
    "light",
    "motion",
    "crossLight",
    "crossMotion",
    "lightMotion",
    "crossLightMotion",
)
SLOTS = np.arange(8)
P, L, M = 1 - 2 * (SLOTS & 1), (SLOTS & 2) - 1, (SLOTS & 4) // 2 - 1
DESIGN = np.stack([P, L, M, P * L, P * M, L * M, P * L * M])
MOVEMENT = [2, 4, 5, 6]
SIGNALS = ("tissue", "core", "tissueMinusShaft")
SCHEDULE = ("cameraStart", "motionPhase", "motionPeriod", "drift", "roll", "zoom")


def energy(values):
    """Contribuciones a la varianza de cada ventana, sumadas dentro de la mano."""
    assert values.ndim == 2 and values.shape[0] == 8 and np.isfinite(values).all()
    effects = DESIGN @ values / 8
    power = effects**2
    np.testing.assert_allclose(power.sum(0), values.var(0), rtol=1e-11, atol=1e-12)
    return power.sum(1)


def last_two(times, limit):
    k = np.searchsorted(times, limit + TOL, side="right")
    assert 2 <= k <= len(times) and limit <= times[-1] + TOL
    return slice(k - 2, k)


def signals(raw):
    assert raw.shape == (8, 39, 150, 4)
    d = raw[:, 1:, :, 1].astype(float) - raw[:, 1:, :, 0].astype(float)
    tissue = np.median(d[:, :, :127], axis=2)
    return {
        "tissue": tissue,
        "core": np.median(d[:, :, :13], axis=2),
        "tissueMinusShaft": tissue - np.median(d[:, :, 135:], axis=2),
    }


def hand(items, rr, folder, doubles):
    seed = items[0]["seed"]
    t = items[0]["T"]
    start = items[0]["start"]
    assert len(items) == len(rr) == 8 and 6 <= t < 8
    schedule = items[0]["schedule90"]
    for i, (item, r) in enumerate(zip(items, rr, strict=True)):
        assert item["seed"] == seed and r["key"] == item["key"]
        assert item["arm90"] == ARMS[i // 2] and item["index82"] == r["slot"] == i
        assert item["motion90"] == bool(i & 4) and item["light90"] == bool(i & 2)
        assert item["T"] == (t if i % 2 == 0 else None)
        assert item["schedule90"] == schedule and item["start"] == start
    detail = get(folder / "audit" / f"{seed}.json")
    assert detail["seed"] == seed
    first = detail["firstDifference"]["camera"]
    assert (
        detail["protectedFrames"]["camera"]
        <= min(first)
        <= max(first)
        < round(start * 30) + 301
    )
    status = "ok"
    if any(r["idx"] is None for r in rr):
        status = "missing"
    elif len({r["onset"] for r in rr}) != 1:
        status = "clock"
    out = {
        "seed": seed,
        "camera": items[0]["camera81"],
        "contrast": "alto" if items[0]["tissue81"] > 1 else "base",
        "status": status,
        "schedule": tuple(schedule[x] for x in SCHEDULE),
        "shift": detail["maxShift90"],
        "ratio": float(np.mean(detail["alignedErrorRatio"])),
        "first": min(first) / 30 - start,
        "available": [int(r["idx"] is not None) for r in rr],
        "near": float(doubles[seed, 0]["maxOnGrid"]) >= 0.89,
    }
    if status != "ok":
        return out
    x = signals(np.stack([load_raw(folder, q) for q in items]))
    times = CLOSE + rr[0]["onset"] - start
    events = []
    for i in range(0, 8, 2):
        j = sustained(x["tissue"][i] - x["tissue"][i + 1], 0.1)
        gate = np.inf if j is None else times[j] - t
        expected = doubles[seed, i]["persistent01Seconds"]
        assert (expected == "") == (j is None)
        assert j is None or abs(times[j] - float(expected)) <= TOL
        events.append(gate)
    out["persistent"] = np.asarray(events)
    out["energy"] = {
        cut: {
            name: energy(values[:, last_two(times, t + cut)])
            for name, values in x.items()
        }
        for cut in CUTS
    }
    return out


def read_group(home, twins, n):
    folder = home / "banco/estres"
    rows = get(folder / "reto.json")
    rr = get(folder / "Lecturas.json")
    with (HERE / twins).open() as stream:
        pairs = [r for r in csv.DictReader(stream) if r["group"] == "estres"]
    doubles = {(int(r["seed"]), int(r["slot"])): r for r in pairs}
    assert len(doubles) == len(pairs) == 4 * n and len(rows) == len(rr) == 8 * n
    with np.load(folder.parent / "luz/estres.npz", allow_pickle=False) as data:
        assert data["keys"].tolist() == [r["key"] for r in rows]
        for field in ("canonical", "rgbCanonical"):
            values = data[field]
            for i in range(2, 8):
                np.testing.assert_array_equal(values[i::8], values[i % 2 :: 8])
    output = [
        hand(rows[i : i + 8], rr[i : i + 8], folder, doubles)
        for i in range(0, len(rows), 8)
    ]
    assert len({r["seed"] for r in output}) == n
    return output


def share(v):
    total = v.sum(axis=1)
    nonzero = total > 0
    active = v[nonzero]
    out = {"active": len(active), "zero": int(sum(~nonzero))}
    if len(active):
        fractions = active / total[nonzero, None]
        avg = fractions.mean(0)
        np.testing.assert_allclose(avg.sum(), 1)
        out["means"] = dict(zip(NAMES, avg.tolist(), strict=True))
        out["motionAndInteractions"] = float(avg[MOVEMENT].sum())
        out["motionLargerThanCross"] = int(sum(active[:, 2] > active[:, 0]))
    return out


def shifts(present):
    return {
        "absentBoth": int(sum(~present[:, 0] & ~present[:, 1])),
        "lost": int(sum(present[:, 0] & ~present[:, 1])),
        "gained": int(sum(~present[:, 0] & present[:, 1])),
        "presentBoth": int(sum(present[:, 0] & present[:, 1])),
    }


def summarize(rows):
    usable = [r for r in rows if r["status"] == "ok"]
    result = {"hands": len(rows), "status": dict(Counter(r["status"] for r in rows))}
    if not usable:
        return result
    result["at"] = {}
    for cut in CUTS:
        obs = np.stack([r["persistent"] for r in usable]) <= cut + TOL
        result["at"][str(cut)] = {
            "variance": {
                name: share(np.stack([r["energy"][cut][name] for r in usable]))
                for name in SIGNALS
            },
            "persistentByArm": dict(zip(ARMS, obs.sum(0).tolist(), strict=True)),
            "addMotion": shifts(obs[:, [0, 2]]),
            "addMotionWithLight": shifts(obs[:, [1, 3]]),
        }
    return result


def report(rows):
    views = {"all": rows, "actual89to90": [r for r in rows if r["near"]]}
    for field in ("contrast", "camera"):
        for label in sorted({r[field] for r in rows}):
            views[label] = [r for r in rows if r[field] == label]
    return {
        "uniqueSchedules": len({r["schedule"] for r in rows}),
        "availableBySlot": np.sum([r["available"] for r in rows], axis=0).tolist(),
        "minMedianMax": {
            key: np.quantile([r[key] for r in rows], [0, 0.5, 1]).tolist()
            for key in ("shift", "ratio", "first")
        },
        "groups": {name: summarize(v) for name, v in views.items()},
    }


if __name__ == "__main__":
    assert __debug__
    a = read_group(HOME, "Gemelos263.csv", 96)
    b = read_group(HOME / "confirmacion", "GemelosConfirmacion.csv", 48)
    assert len({r["seed"] for r in a + b}) == 144
    overlap = len({r["schedule"] for r in a} & {r["schedule"] for r in b})
    write(
        HERE / "Movimiento.json",
        {"sharedSchedules": overlap, "primary": report(a), "confirmation": report(b)},
    )
