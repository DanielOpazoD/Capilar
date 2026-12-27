"""Tríos de entrenamiento en 24 tejidos simulados con control detenido."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "build/ciclos414/trios"
SEEDS = range(30903001, 30903025)
GROUPS = {"examen": SEEDS}


def schedule(seed):
    """Muestreo de tres velocidades a 30 Hz y de una parada emparejada."""
    import numpy as np

    rng = np.random.default_rng([415, seed])
    t = [int(rng.integers(lo, hi)) for lo, hi in ((135, 201), (201, 238), (240, 262))]
    slot = (seed - SEEDS.start) % 3
    return [v / 30 for v in t], slot


def design(seed):
    from unittest.mock import patch

    import banco406

    with patch.object(banco406, "GROUPS", GROUPS):
        return banco406.design(seed)


def factors(seed):
    from unittest.mock import patch

    import banco406

    with patch.object(banco406, "GROUPS", GROUPS):
        return banco406.factors(seed)


def make(seed, *, include_stop=True):
    import subprocess
    from types import SimpleNamespace
    from unittest.mock import patch

    import banco69
    import numpy as np
    from banco323 import g
    from banco354 import curve
    from factorial362 import Branch

    conditions = factors(seed)

    dst = ROOT / f"meta/{seed}.json"
    if dst.exists():
        return seed
    tag, _, limit, amp, arm = design(seed)
    goals, matched = schedule(seed)
    first = GROUPS[tag].start
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    cfg.update(hand=seed, arm90=arm, exposure81=1.0, crf=18)
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    assert cfg["wave"] and cfg["fps"] == 30
    t = np.arange(-n, 301) / 30
    rows = []

    class CheckedBranch(Branch):
        def write(self, buf):
            if self.index < self.start:
                self.prefix.update(buf)
            return super().write(buf)

    for family in ("hill", "doble"):
        for j in range(4 if include_stop else 3):
            stop = j == 3
            case = "detenida" if stop else "llega"
            slot = matched if stop else j
            goal = goals[slot]
            r = dict(
                cfg,
                goal=goal if case == "llega" else None,
                virtual=goal,
                tissue81=amp,
                family=family,
                case="parada" if stop else "lento",
                mode="brusca" if stop else "completa",
                soft=0.0,
                ceiling=limit if stop else 0,
            )
            _, _, _, d, _ = curve(h, r, t)
            if stop:
                assert abs(d.min() - limit) < 1e-6 and d.min() > 0.1
            else:
                assert np.flatnonzero(d[n:] <= 0.1 + 1e-8)[0] == round(goal * 30)
            paths = {}
            for k in conditions:
                name = sha256(f"415.{seed}.{family}.{j}.{k}".encode()).hexdigest()[:24]
                paths[k] = ROOT / "clips" / (name + ".mp4")
            r["key"] = paths[conditions[0]].stem
            pipe = CheckedBranch(paths, h.rest.shape, n, seed, pos, tag="examen")
            pipe.prefix = sha256()
            pipe.rates = sorted({k[-1] for k in conditions})
            cam = b.sim.Shade(r, h)
            cam.refine = True
            with patch.object(
                banco69,
                "subprocess",
                SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
            ):
                obs = b.paint(h, r, ROOT / "clips", cam, curve)
            for k, path in paths.items():
                light, motion, crf = k
                assert (
                    pipe.feed[k].digest() == pipe.feed[light, motion, 46 - crf].digest()
                )
                rows.append(
                    {
                        "key": path.stem,
                        "seed": seed,
                        "slot": slot,
                        "prefix": pipe.prefix.hexdigest(),
                        "family": family,
                        "light": light,
                        "motion": motion,
                        "crf": crf,
                        "contrast": amp,
                        "glove": bool(obs["glove"]),
                        "start": n / 30,
                        "T": r["goal"],
                        "limit": 1 - limit if stop else None,
                        "case": case,
                        "raw": pipe.raw.hexdigest(),
                        "feed": pipe.feed[k].hexdigest(),
                        "sha": sha256(path.read_bytes()).hexdigest(),
                        "latent": np.interp(0.5 + 0.25 * np.arange(38), t, d)
                        .round(7)
                        .tolist(),
                    }
                )
    tmp = dst.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(dst)
    return seed


def renderer():
    import escenas366 as s

    s.SETS = GROUPS
    s.B = ROOT
    s.init()


def render():
    for name in ("clips", "meta", "perfiles"):
        (ROOT / name).mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(5, initializer=renderer) as pool:
        for result in pool.map(make, SEEDS):
            print(result, flush=True)


def initialize():
    import cv2
    import torch

    cv2.setNumThreads(1)
    torch.set_num_threads(1)


def capture(item):
    from optica342 import capture as extract
    from preparar355 import raw
    from tejido343 import observation

    path = ROOT / "clips" / (item["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == item["sha"]
    result = extract(path)
    if "reject" in result:
        return None
    return result["start"], raw(observation(**result))


def rows():
    result = []
    for seed in SEEDS:
        group = json.loads((ROOT / f"meta/{seed}.json").read_text())
        assert len(group) == 32 and {r["seed"] for r in group} == {seed}
        assert len({r["prefix"] for r in group}) == 1
        result += group
    assert len({r["key"] for r in result}) == len(result)
    return result


def features(profiles):
    from datos402 import expand, observations
    from preparar355 import combine
    from red367 import input_data

    z = combine(profiles)
    inp = {
        k: input_data(z, d) for k, d in [("std", 0), ("minus", -0.65), ("plus", 0.65)]
    }
    return expand(observations(z, inp), z)


def indices(rr):
    from collections import defaultdict

    import numpy as np

    groups = defaultdict(list)
    for j, r in enumerate(rr):
        if r["T"]:
            groups[r["seed"], r["family"], r["light"], r["motion"], r["crf"]].append(j)
    return np.array(
        [sorted(g, key=lambda j: rr[j]["T"]) for g in groups.values() if len(g) == 3],
        dtype=np.int64,
    ).reshape(-1, 3)


def same_time_pairs(rr):
    """Una llegada Hill y una doble con la misma mano y las mismas condiciones."""
    from collections import defaultdict

    import numpy as np

    groups = defaultdict(dict)
    for i, r in enumerate(rr):
        if not r["T"]:
            continue
        key = r["seed"], r["light"], r["motion"], r["crf"], r["T"]
        assert r["family"] in ("hill", "doble") and r["family"] not in groups[key]
        groups[key][r["family"]] = i
    return np.asarray(
        [[g["hill"], g["doble"]] for g in groups.values() if len(g) == 2],
        dtype=np.int64,
    ).reshape(-1, 2)


def save(rr, profiles, starts):
    import numpy as np
    from datos384 import pairs
    from tejido343 import realign

    x = np.concatenate(
        [features(profiles[i : i + 64]) for i in range(0, len(profiles), 64)]
    )
    assert x.shape == (len(rr), 38, 124) and np.isfinite(x).all()
    match = pairs(
        [{**r, "light": (r["light"], r["motion"], r["crf"], r["slot"])} for r in rr]
    )
    labels = np.asarray(
        [
            [
                r["T"] or 0,
                int(r["case"] == "detenida"),
                int(r["family"] == "doble"),
                *realign(r["latent"], st - r["start"]),
                m,
            ]
            for r, st, m in zip(rr, starts, match, strict=True)
        ],
        np.float32,
    )
    assert labels.shape == (len(rr), 42) and np.isfinite(labels).all()
    trios = indices(rr)
    arrays = {
        k: np.array([r[k] for r in rr])
        for k in (
            "seed",
            "key",
            "sha",
            "crf",
            "motion",
            "light",
            "glove",
            "slot",
            "start",
            "contrast",
        )
    }
    arrays.update(
        X=x,
        labels=labels,
        T=labels[:, 0],
        trios=trios,
        formas=same_time_pairs(rr),
        double=labels[:, 2].astype(bool),
        valid=np.ones(len(rr), dtype=bool),
        origin=np.array(starts),
    )
    assert np.all(np.diff(arrays["T"][trios], axis=1) > 0)
    assert np.all(np.ptp(arrays["seed"][trios], axis=1) == 0)
    hill, doble = arrays["formas"].T
    assert len(hill) > 0
    assert (arrays["T"][hill] == arrays["T"][doble]).all()
    assert not arrays["double"][hill].any() and arrays["double"][doble].all()
    tmp = ROOT / "tmp415.npz"
    np.savez_compressed(tmp, **arrays)
    tmp.replace(ROOT / "trios415.npz")
    print(
        "perfiles",
        len(rr),
        "trios",
        len(trios),
        "formas",
        len(hill),
        "parejas",
        int(sum(match >= 0) // 2),
        flush=True,
    )


def extract():
    from collections import Counter

    rr = rows()
    counts = Counter(r["sha"] for r in rr)
    picks = [r for r in rr if counts[r["sha"]] == 1]
    accepted = []
    profiles = []
    starts = []
    with ProcessPoolExecutor(5, initializer=initialize) as workers:
        for i, (r, data) in enumerate(
            zip(picks, workers.map(capture, picks), strict=True)
        ):
            if data is not None:
                st, z = data
                accepted.append(r)
                profiles.append(z)
                starts.append(st)
            if i % 48 == 47:
                print("leidos", i + 1, flush=True)
    initialize()
    save(accepted, profiles, starts)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Se requieren comprobaciones activas")
    {"render": render, "extract": extract}[sys.argv[1]]()
