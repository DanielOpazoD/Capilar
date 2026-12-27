"""Prueba adicional de sombra de contacto. Semillas nuevas, mismos pesos y sin reajuste."""

import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import numpy as np
from banco63 import decide, pool_init, read, visit
from banco64 import geometry

from banco65 import KINDS, key, make_cases
from datos65 import ROOT, save
from dinamica65 import COVERED, FREE, examine
from motor65 import render
from piel65 import plate

SEEDS = range(2101081, 2101109)
SHADOW = {"suave": 0.0, "contacto": 0.65, "profunda": 0.92}
NAME = "sombra65"
BASE = ROOT / NAME


def work(seed):
    stage = "giro" if seed % 2 else "usual"
    cfg, h = plate(stage, seed, "movil", False)
    data = []
    z = []
    curves = {}
    for arm, light in SHADOW.items():
        for j, (law, y, v) in enumerate(make_cases(seed)):
            identifier = key(seed, arm, j)
            rec = dict(
                cfg, key=identifier, law61=law, goal=y, virtual=v, limit61=0.105, contact65=light
            )
            if j == 4:
                rec["delay54"] *= 2
            meta, cam, truth = render(BASE / "clips", h, rec, h, refine=True)
            digest = sha256(np.ascontiguousarray(truth[1]).tobytes()).hexdigest()
            if light == 0.0:
                curves[j] = digest
            assert digest == curves[j]
            path = BASE / "clips" / (identifier + ".mp4")
            marker = None
            if j == 0:
                g = geometry(h, cam.still)
                if g is not None:
                    idx = [round((rec["start"] + t) * cfg["fps"]) for t in COVERED + FREE]
                    marker = examine(path, g["top"], g["v"], g["d"], idx, [g["location"]] * len(idx))
            e, detail = decide(*visit(path), "60")
            obs, why = read(path)
            r = dict(
                key=identifier,
                sha=meta["sha256"],
                seed=seed,
                arm=arm,
                case=KINDS[j],
                condition=stage,
                T=y,
                slot=h.p65["slot"],
                rep=h.p65["rep"],
                glove=bool(h.glove),
                start=cfg["start"],
                curve=digest,
                reason=why,
                why=detail["why"],
                base={k: float(e[k]) for k in ("onset", "at", "t90")} if e else None,
                marker=marker,
                inverse=cam.maxResidual,
                before=sha256(cam.still.tobytes()).hexdigest(),
            )
            if obs:
                r.update(onset=float(obs["onset"]), at=float(obs["at"]))
                z.append(
                    dict(
                        index=len(data),
                        **{k: obs[k] for k in ("x", "z", "rest", "zr", "support", "q", "qr")},
                    )
                )
            data.append(r)
    assert len({r["before"] for r in data}) == 1
    if z:
        np.savez(BASE / f"{seed}.npz", **{k: np.stack([s[k] for s in z]) for k in z[0]})
    save(BASE / f"{seed}.json", data)
    return seed


def collect():
    data = []
    allz = []
    for i in SEEDS:
        p = BASE / f"{i}.npz"
        if p.exists():
            with np.load(p, allow_pickle=False) as v:
                z = dict(v)
            z["index"] += len(data)
            allz.append(z)
        data.extend(json.loads((BASE / f"{i}.json").read_text()))
    assert len(data) == len(SEEDS) * len(KINDS) * len(SHADOW) == len({r["sha"] for r in data})
    first = json.loads((ROOT / "prueba65.json").read_text())
    assert not ({(r["atlas"], r["slot"]) for r in first} & {(r["rep"], r["slot"]) for r in data})
    save(ROOT / (NAME + ".json"), data)
    np.savez(ROOT / f"{NAME}-vid.npz", **{k: np.concatenate([a[k] for a in allz]) for k in allz[0]})


def run():
    t = time.monotonic()
    (BASE / "clips").mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(int(os.getenv("NCPU", "10")), initializer=pool_init) as p:
        for j, i in enumerate(p.map(work, SEEDS)):
            if (j + 1) % 4 == 0:
                print(j + 1, round(time.monotonic() - t, 1), flush=True)
    collect()


if __name__ == "__main__":
    run()
