"""Banco separado de entrenamiento. No modifica el desafío de 48 manos ni consume sus capturas."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import monotonic

import numpy as np
from latente83 import GRID

import estres90 as base

HERE = Path(__file__).resolve().parent
TEST = HERE.parents[2] / "build" / "ciclos90" / "estres"
ROOT = TEST.parent / "simetrico"
FOLDER = ROOT / "reto"
SEEDS = range(4200001, 4200097)


def design(seed):
    # El orden de asignación es exclusivo del banco de desarrollo.
    assert seed in SEEDS
    i = seed - SEEDS.start
    camera = ("examen", "replica")[(i // 24) % 2]
    augmented = i % 24 >= 12
    slot = int(np.random.default_rng([90521, i // 12]).permutation(12)[i % 12])
    a, b = base.BANDS[slot % 4]
    rng = np.random.default_rng([90111, seed])
    target = float(a + (b - a) * (slot // 4 + rng.uniform()) / 3.0)
    if i % 48 < 12 and slot == 0:
        target = 1.30
    if i % 48 >= 36 and slot == 11:
        target = 9.50
    tissue = (2.0, 3.25, 4.5)[slot // 4] if augmented else 1.0
    exposure = float(rng.choice([0.88, 1.16, 1.48, 1.8, 2.1])) if augmented else 1.0
    return camera, tissue, exposure, target


def init():
    # Módulo privado del proceso de trabajo. No escribir nada en el banco de prueba.
    base.ROOT = ROOT
    base.FOLDER = FOLDER
    base.SEEDS = SEEDS
    base.design = design
    base.init()
    import capturar82

    assert base.sim.ROOT == capturar82.HOME == ROOT != TEST


def reference(seed, batch):
    # Las 38 posiciones son las de latente83. La única información usada de la captura
    # es el reloj de segmentación (start=-1 representa ausencia de perfil).
    curves = np.zeros((8, 38), dtype="f")
    canonical = np.zeros_like(curves)
    assert GRID.shape == (38,)
    for j, ((r, h, _, _), item) in enumerate(
        zip(base.series("reto", seed), batch, strict=True)
    ):
        assert (item["key"], item["T"], item["index82"]) == (r["key"], r["goal"], j)
        clock = np.arange(-round(30 * r["start"]), 301) / 30
        d = base.sim.fields(h, r, clock)[3]
        canonical[j] = np.interp(GRID, clock, d)
        if j >= 2:
            np.testing.assert_array_equal(canonical[j], canonical[j % 2])
        with np.load(ROOT / "raw" / (item["key"] + ".npz"), allow_pickle=False) as f:
            assert f["digest"].item() == item["sha"]
            start = float(f["start"])
        if start == -1:
            continue
        q = GRID + (start - r["start"])
        assert clock[0] <= q.min() <= q.max() <= clock[-1]
        curves[j] = np.interp(q, clock, d)
    assert np.isfinite(curves).all() and np.isfinite(canonical).all()
    return curves, canonical


def work(seed):
    assert base.generate(seed) == seed
    from auditar90 import check

    batch, report = check(seed)
    d, canonical = reference(seed, batch)
    keys = [r["key"] for r in batch]
    save_reference(ROOT / "bloques" / f"{seed}.npz", keys, d, canonical)
    return seed, batch, report, d, canonical


def save_reference(path, keys, d, canonical):
    if not path.exists():
        tmp = path.with_suffix(".tmp.npz")
        np.savez(tmp, keys=keys, d=d, canonical=canonical)
        tmp.replace(path)
    with np.load(path, allow_pickle=False) as f:
        assert f["keys"].tolist() == keys
        np.testing.assert_array_equal(f["d"], d)
        np.testing.assert_array_equal(f["canonical"], canonical)


def verify_test():
    marker = base.read(TEST / "ready.json")
    for k, digest in marker["code"].items():
        assert base.digest(HERE / k) == digest
    for k, digest in marker["sha256"].items():
        assert base.digest(TEST / k) == digest
    assert marker["hands"] == 48 and marker["videos"] == 384
    return base.digest(TEST / "ready.json")


def seal(blocks, test_hash):
    assert verify_test() == test_hash
    assert set(blocks) == set(SEEDS)
    rows = [r for seed in SEEDS for r in blocks[seed][0]]
    reports = [blocks[seed][1] for seed in SEEDS]
    keys = [r["key"] for r in rows]
    assert len(rows) == len(set(keys)) == len({r["sha"] for r in rows}) == 768
    assert (
        set(keys)
        == {p.stem for p in (ROOT / "raw").glob("*.npz")}
        == {p.stem for p in (FOLDER / "clips").glob("*.mp4")}
    )
    historical = base.read(TEST / "reto.json")
    for k in ("seed", "key", "sha"):
        assert not {r[k] for r in historical}.intersection(r[k] for r in rows)
    strata = Counter(
        (
            r["camera81"],
            r["tissue81"] > 1,
            int(np.searchsorted([4, 6, 8], r["T"], side="right")),
        )
        for r in rows[::8]
    )
    assert len(strata) == 16 and set(strata.values()) == {6}
    d = np.concatenate([blocks[seed][2] for seed in SEEDS])
    canonical = np.concatenate([blocks[seed][3] for seed in SEEDS])
    assert d.shape == canonical.shape == (768, 38)
    save_reference(ROOT / "referencia.npz", keys, d, canonical)
    base.atomic(ROOT / "reto.json", rows)
    summary = dict(
        hands=96,
        videos=768,
        cells=16,
        perCell=6,
        gloves=sum(r["glove"] for r in rows[::8]),
        earlyDifferences=0,
        pairsByIntervention=384,
        identicalStopPairs=sum(r["indistinguishable"] for r in reports),
        lightPositive=int((np.array([r["avgGainRGB"] for r in reports]) > 0).sum()),
        alignmentImproved=int(
            (np.array([r["alignedErrorRatio"] for r in reports]) < 1).sum()
        ),
        details=reports,
    )
    base.atomic(ROOT / "intervencion.json", summary)
    stamp = dict(
        group="reto",
        hands=96,
        videos=768,
        raw=768,
        referenceShape=list(d.shape),
        role="desarrollo",
        testMarker=test_hash,
        sha256={
            f: base.digest(ROOT / f)
            for f in ("referencia.npz", "reto.json", "intervencion.json")
        },
        code={
            f: base.digest(HERE / f)
            for f in ("estres90.py", "auditar90.py", "simetrico90.py", "entorno.sh")
        },
    )
    base.atomic(ROOT / "ready.json", stamp)
    print("READY", stamp, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3, choices=(1, 2, 3))
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("No usar -O")
    token = verify_test()
    assert ROOT.resolve() != TEST.resolve()
    for path in (FOLDER / "clips", ROOT / "raw", ROOT / "bloques"):
        path.mkdir(parents=True, exist_ok=True)
        assert path.resolve().is_relative_to(ROOT.resolve())
    t0 = monotonic()
    blocks = {}
    with ProcessPoolExecutor(args.workers, initializer=init) as pool:
        tasks = [pool.submit(work, s) for s in SEEDS]
        for i, job in enumerate(as_completed(tasks), 1):
            seed, *data = job.result()
            blocks[seed] = data
            print("raw", i, seed, round(monotonic() - t0, 1), flush=True)
    seal(blocks, token)


if __name__ == "__main__":
    main()
