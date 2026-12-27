"""Estudio factorial sobre manos fuera de los tres conjuntos de evaluación."""

import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import monotonic

import numpy as np
from optica_auditoria80 import REF, sample
from realismo78 import geometry, metrics

from banco81 import ROOT, banco, render

HERE = Path(__file__).resolve().parent
DEST = ROOT / "factorial"
HANDS = range(3670001, 3670017)
EXPOSURES = (1.0, 2.1)
TISSUE = (1.0, 3.25, 4.5)
METRICS = (
    "d18_green",
    "d18_near_ceiling_r",
    "d18_delta_green",
    "d18_texture_pct",
    "d18_crease_contrast_pct",
    "d18_red",
    "d18_blue",
    "tracking_disagreement_d",
)


def row(seed):
    camera = "examen" if seed < 3670009 else "replica"
    r, h, _, _ = next(banco.series(camera, seed))
    pos, _ = banco.sim.material(h, r)
    xy = (pos + 0.5) * [48 / h.rest.shape[1], 80 / h.rest.shape[0]] - 0.5
    g = geometry(camera, dict(r, seed=seed, xy=xy.tolist()))
    t = np.arange(-round(r["start"] * 30), 301) / 30
    original = banco.sim.fields(h, r, t)

    def frozen(hand, cfg, when):
        measured = banco.sim.fields(hand, cfg, when)
        for a, b in zip(original, measured, strict=True):
            np.testing.assert_array_equal(a, b)
        return measured

    results = []
    h.baseMaps = {}
    for tissue in TISSUE:
        for exposure in EXPOSURES:
            key = sha256(f"81/{seed}/{tissue}/{exposure}".encode()).hexdigest()[:24]
            cfg = dict(r, key=key, tissue81=tissue, exposure81=exposure)
            cam = banco.sim.Shade(cfg, h)
            cam.refine = True
            meta = render(h, cfg, DEST / "clips", cam, frozen)
            path = DEST / "clips" / (key + ".mp4")
            assert (
                cam.n == 300 and meta["sha256"] == sha256(path.read_bytes()).hexdigest()
            )
            measured = metrics(sample(path, r["start"]), g) if g is not None else {}
            selected = {k: measured[k] for k in METRICS if k in measured}
            results.append(
                dict(
                    tissue=tissue,
                    exposure=exposure,
                    key=key,
                    sha=meta["sha256"],
                    metrics=selected,
                )
            )
    data = dict(
        seed=seed,
        camera=camera,
        T=r["goal"],
        geometry=g is not None,
        glove=bool(h.glove),
        rows=results,
    )
    (DEST / f"{seed}.json").write_text(json.dumps(data, allow_nan=False))
    return data


def summarize(data):
    ref = json.loads(REF.read_text())["metrics"]
    usable = [d for d in data if d["geometry"]]
    summary = []
    assert len(data) == 16 and len({r["sha"] for d in data for r in d["rows"]}) == 96
    for i in range(len(TISSUE) * len(EXPOSURES)):
        target = usable[0]["rows"][i]
        out = dict(tissue=target["tissue"], exposure=target["exposure"])
        for k in METRICS:
            y = np.array([d["rows"][i]["metrics"][k] for d in usable])
            base = np.array([d["rows"][0]["metrics"][k] for d in usable])
            z = ref.get(k, {}).get("example")
            stat = dict(
                median=float(np.median(y)),
                change=float(np.median(y - base)),
                q10=float(np.quantile(y, 0.1)),
                q90=float(np.quantile(y, 0.9)),
            )
            if z is not None:
                stat.update(
                    example=z,
                    distance=float(np.median(abs(y - z))),
                    closer=int((abs(y - z) < abs(base - z)).sum()),
                )
            out[k] = stat
        summary.append(out)
    report = dict(
        hands=len(data),
        usable=len(usable),
        gloves=sum(r["glove"] for r in usable),
        range=[min(r["T"] for r in usable), max(r["T"] for r in usable)],
        report=summary,
        source=sha256(REF.read_bytes()).hexdigest(),
        manifest=sha256((DEST / "banco.json").read_bytes()).hexdigest(),
    )
    (HERE / "Factorial.json").write_text(
        json.dumps(report, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("No usar -O")
    (DEST / "clips").mkdir(parents=True, exist_ok=False)
    tic = monotonic()
    with ProcessPoolExecutor(2, initializer=banco.sim.pool_init) as pool:
        data = []
        for r in pool.map(row, HANDS):
            print(r["seed"], r["geometry"], round(monotonic() - tic, 1), flush=True)
            data.append(r)
    (DEST / "banco.json").write_text(json.dumps(data, allow_nan=False))
    summarize(data)
