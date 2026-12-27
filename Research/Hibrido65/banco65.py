"""Factorial por mano. Las cuatro escenas comparten el estímulo, las perturbaciones y la semilla."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import cv2 as cv
import numpy as np
from banco63 import decide, labels, pool_init, read, visit
from banco64 import geometry
from banco64 import make_cases as base_cases
from bandas64 import band, save

from datos65 import ROOT, cap_depth
from motor65 import render
from piel65 import ARMS, plate

IDS = {"piloto65": range(2100001, 2100005), "prueba65": range(2101001, 2101081)}
# Repetición técnica posterior. Las únicas cinco manos con residuo superior a 0,12 px.
IDS["correccion65"] = (2101013, 2101040, 2101041, 2101058, 2101072)
KINDS = ["rapido", "lento", "detenido", "nulo", "dobleTiempo"]


def make_cases(seed):
    v = base_cases(seed)
    kind, y, _ = v[0]
    return v + [(kind, 2 * y, 2 * y)]


def key(seed, arm, j):
    return sha256(f"65/{seed}/{arm}/{j}".encode()).hexdigest()[:24]


def work(args):
    name, seed = args
    dest = ROOT / name
    rows = []
    signals = []
    rests = []
    setup = "giro" if seed % 2 else "usual"
    ref = None
    for mode, arm in enumerate(ARMS):
        cfg, h = plate(setup, seed, arm, name == "piloto65")
        if mode == 0:
            ref, config = h, cfg
        else:
            assert cfg == config and h.target == ref.target and h.glove == ref.glove
        if mode == 1:
            fixed = (h.owner, h.depth)
        if mode >= 2:
            np.testing.assert_array_equal(h.owner, fixed[0])
            np.testing.assert_array_equal(h.depth, fixed[1])
        if arm == "piel":
            rest = h.rest
        if arm == "movil":
            np.testing.assert_array_equal(h.rest, rest)
        for j, (law, y, v) in enumerate(make_cases(seed)):
            identifier = key(seed, arm, j)
            rec = dict(cfg, key=identifier, law61=law, goal=y, virtual=v, limit61=0.105)
            if j == 4:
                rec["delay54"] *= 2
            meta, cam, truth = render(
                dest / "clips", h, rec, ref, refine=name == "correccion65" and arm == "movil"
            )
            if j == 0:
                fast = truth
            if j == 4:
                t, d = truth
                ix = (t >= 0) & (t <= 9.99)
                assert np.max(abs(d[ix] - np.interp(t[ix] / 2, *fast))) < 0.015
            path = dest / "clips" / (identifier + ".mp4")
            if j == 0:
                cap = cv.VideoCapture(str(path))
                ok, first = cap.read()
                cap.release()
                assert ok
                g = geometry(h, first)
                if g is not None:
                    mask = (h.owner == h.target).astype("f")
                    m = band(mask, g["top"], g["v"], g["d"], 96, 1.5, 2.5)
                    caplen, fit, widths = cap_depth(m)
                    native = geometry(h, cam.still)
                    rests.append(
                        dict(
                            g,
                            mode=mode,
                            seed=seed,
                            raw=native["patch"],
                            caplen=caplen,
                            fit=fit,
                            widths=widths,
                        )
                    )
            e, detail = decide(*visit(path), "60")
            obs, reason = read(path)
            row = dict(
                key=identifier,
                sha=meta["sha256"],
                before=sha256(cam.still.tobytes()).hexdigest(),
                atlas=h.p65["rep"],
                slot=h.p65["slot"],
                cap=h.p65["length"] / 16,
                tau=h.p65["tau"].tolist(),
                jac=float(h.p65["jac"].min()),
                maxMotion=float(cam.maxMotion),
                inverseError=float(cam.maxResidual),
                seed=seed,
                arm=arm,
                condition=setup,
                case=KINDS[j],
                kind=law,
                glove=bool(h.glove),
                T=y,
                start=rec["start"],
                fps=cfg["fps"],
                width=cfg["width"],
                crf=cfg["crf"],
                release=cfg["release"],
                reason=reason,
                why=detail["why"],
                curve=sha256(np.ascontiguousarray(truth[1]).tobytes()).hexdigest(),
                base={k: float(e[k]) for k in ("onset", "at", "t90")} if e else None,
            )
            if mode:
                assert rows[j]["curve"] == row["curve"]
            if obs:
                f, a, unit = labels(rec, h, cam, truth, obs["geom"])
                item = {k: obs[k] for k in ("x", "z", "rest", "zr", "support", "q", "qr")}
                signals.append(dict(item, index=len(rows), flow=f, unit=unit, aux=a))
                row.update(onset=float(obs["onset"]), at=float(obs["at"]))
            rows.append(row)
    for tag in ARMS:
        assert len({x["before"] for x in rows if x["arm"] == tag}) == 1
    assert rows[-1]["before"] == rows[-6]["before"]
    for values, kind in [(signals, "vid"), (rests, "still")]:
        if values:
            np.savez(
                dest / f"{seed}-{kind}.npz",
                **{k: np.stack([s[k] for s in values]) for k in values[0]},
            )
    save(dest / f"{seed}.json", rows)
    return seed


def collect(name):
    dest = ROOT / name
    rows = []
    blocks = {"still": [], "vid": []}
    for seed in IDS[name]:
        for kind in blocks:
            f = dest / f"{seed}-{kind}.npz"
            if f.exists():
                with np.load(f, allow_pickle=False) as a:
                    z = dict(a)
                if kind == "vid":
                    z["index"] += len(rows)
                blocks[kind].append(z)
        rows.extend(json.loads((dest / f"{seed}.json").read_text()))
    assert len(rows) == len(IDS[name]) * len(KINDS) * len(ARMS) and len(
        {r["sha"] for r in rows}
    ) == len(rows)
    for kind, v in blocks.items():
        if not v:
            continue
        z = {k: np.concatenate([b[k] for b in v]) for k in v[0]}
        if kind == "vid":
            assert np.array_equal(z["index"], [j for j, r in enumerate(rows) if r["reason"] == "ok"])
        np.savez(ROOT / f"{name}-{kind}.npz", **z)
        print(kind, len(z[list(z)[0]]))
    save(ROOT / (name + ".json"), rows)


if __name__ == "__main__":
    start = time.monotonic()
    name = sys.argv[1]
    (ROOT / name / "clips").mkdir(parents=True, exist_ok=True)
    if name == "prueba65":
        for k in range(3):
            a = ROOT / "gpu" / f"atlas{k}.npz"
            card = json.loads(a.with_suffix(".json").read_text())
            assert card["sha256"] == sha256(a.read_bytes()).hexdigest() and card["index"] == k
            assert (
                "RTX PRO 6000" in card["gpu"]
                and card["input"] == sha256((ROOT / "estadisticas.json").read_bytes()).hexdigest()
            )
    with ProcessPoolExecutor(int(os.getenv("NCPU", "10")), initializer=pool_init) as pool:
        for i, s in enumerate(pool.map(work, [(name, seed) for seed in IDS[name]])):
            if (i + 1) % 4 == 0:
                print(i + 1, round(time.monotonic() - start, 1), flush=True)
    collect(name)
