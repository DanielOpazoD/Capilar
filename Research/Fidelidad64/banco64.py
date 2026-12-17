"""Factorial por mano. Las tres escenas comparten el estímulo, las perturbaciones y la semilla."""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import cv2 as cv
import numpy as np
from banco63 import decide, labels, pool_init, read, render, visit

from bandas64 import ROOT, band, frame, save
from pliegues64 import arms, scene

IDS = {"piloto64": range(2000001, 2000005), "ensayo64": range(2001001, 2001081)}
IDS["trama64"] = range(2002001, 2002081)  # manos nuevas, sin reciclar el primer ensayo
IDS["fino64"] = IDS["ensayo64"]  # mismas semillas, con CRF 0 sobre YUV 4:2:0
KINDS = ["rapido", "lento", "detenido", "nulo"]


def make_cases(seed):
    r = np.random.default_rng([6491, seed])
    law = ("simple", "doble", "pausa")[seed % 3]
    y = r.uniform(1.35, 3.75)
    z = r.uniform(6.0, 9.2)
    return [(law, y, y), (law, z, z), ("detenido", None, y), ("nulo", None, 2.0)]


def key(seed, arm, j):
    return sha256(f"64/{seed}/{arm}/{j}".encode()).hexdigest()[:24]


def geometry(h, frame0):
    m = (h.owner == h.target).astype("f")
    g = frame(m, h.ref64["tip"], h.ref64["base"])
    if g is None:
        return None
    origin, v, d = g
    ratio = 90.0 / frame0.shape[1]
    normalized = band(frame0, *g, 96)
    scaled = band(
        cv.resize(frame0, (90, 160), interpolation=cv.INTER_AREA),
        (origin + 0.5) * ratio - 0.5,
        v,
        d * ratio,
        96,
    )
    return dict(
        patch=normalized,
        low=scaled,
        d=d,
        top=origin,
        v=v,
        location=float((h.ref64["mark"] - origin) @ v / d),
    )


def work(args):
    name, seed = args
    dest = ROOT / name
    rows = []
    signals = []
    rests = []
    setup = "giro" if seed % 2 else "usual"
    ref = None
    for mode, arm in enumerate(arms(name)):
        cfg, h = scene(setup, seed, arm)
        if name == "fino64":
            cfg["crf"] = 0
        snapshot = (cfg, h.depth.copy(), h.owner.copy())
        if ref is None:
            ref = snapshot
            optical_weights = h.local
        else:
            assert (
                ref[0] == cfg
                and np.array_equal(h.depth, ref[1])
                and np.array_equal(h.owner, ref[2])
            )
        # El peso antiguo depende del albedo. Fijarlo en la escena original para no cambiar el objetivo.
        h.local = optical_weights
        for j, (law, y, v) in enumerate(make_cases(seed)):
            identifier = key(seed, arm, j)
            rec = dict(cfg, key=identifier, law61=law, goal=y, virtual=v, limit61=0.105)
            meta, cam, truth = render(dest / "clips", h, rec)
            path = dest / "clips" / (identifier + ".mp4")
            if j == 0:
                cap = cv.VideoCapture(str(path))
                ok, first = cap.read()
                cap.release()
                assert ok
                g = geometry(h, first)
                if g is not None:
                    rests.append(dict(g, mode=mode, seed=seed))
            e, detail = decide(*visit(path), "60")
            obs, reason = read(path)
            row = dict(
                key=identifier,
                sha=meta["sha256"],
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
    assert len(rows) == len(IDS[name]) * 12 and len({r["sha"] for r in rows}) == len(rows)
    if name == "fino64":
        prev = json.loads((ROOT / "ensayo64.json").read_text())
        assert [r["key"] for r in rows] == [r["key"] for r in prev]
        assert [r["curve"] for r in rows] == [r["curve"] for r in prev]
    for kind, v in blocks.items():
        if not v:
            continue
        z = {k: np.concatenate([b[k] for b in v]) for k in v[0]}
        if kind == "vid":
            assert np.array_equal(
                z["index"], [j for j, r in enumerate(rows) if r["reason"] == "ok"]
            )
        np.savez(ROOT / f"{name}-{kind}.npz", **z)
        print(kind, len(z[list(z)[0]]))
    save(ROOT / (name + ".json"), rows)


if __name__ == "__main__":
    start = time.monotonic()
    name = sys.argv[1]
    (ROOT / name / "clips").mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv("NCPU", "10")), initializer=pool_init) as pool:
        for i, s in enumerate(pool.map(work, [(name, seed) for seed in IDS[name]])):
            if (i + 1) % 4 == 0:
                print(i + 1, round(time.monotonic() - start, 1), flush=True)
    collect(name)
