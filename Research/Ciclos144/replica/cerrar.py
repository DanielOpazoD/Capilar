"""Cierre independiente de la réplica. No se calculan puntuaciones ni se leen dictámenes."""

import argparse
from collections import Counter
from hashlib import sha256
from time import sleep
from unittest.mock import patch

import numpy as np
import datos
from generar import HERE, ROOT, FOLDER, SEEDS, design, base
from integridad144 import history


def previous():
    seeds, keys, hashes = history()
    initial = ROOT.parents[1]
    for name, arms in (
        ("149", ("prueba", "testigo")),
        ("deriva", ("reto",)),
        ("estres", ("reto",)),
    ):
        directory = initial / name
        seal = base.read(directory / "ready.json")
        for arm in arms:
            path = directory / (arm + ".json")
            assert base.digest(path) == seal["sha256"][path.name]
            for row in base.read(path):
                seeds.add(row["seed"])
                keys.add(row["key"])
                hashes.add(row["sha"])
    for variant in ("original", "crf18", "crf12", "crf0", "rgb0"):
        path = initial.parent / "ciclos126" / "compresion" / variant / "reto.json"
        hashes.update(r["sha"] for r in base.read(path))
    for variant in ("crf27", "crf18", "rgb0"):
        for file in (initial / "compresion" / "6900052" / variant).glob("*.mp4"):
            hashes.add(base.digest(file))
    return seeds, keys, hashes


def seal():
    reports = [base.read(ROOT / "audit" / f"{s}.json") for s in SEEDS]
    rows = [r for s in SEEDS for r in base.read(FOLDER / f"{s}.json")]
    keys = {r["key"] for r in rows}
    hashes = {r["sha"] for r in rows}
    assert len(rows) == len(keys) == 768
    assert keys == {p.stem for p in (ROOT / "raw").glob("*.npz")}
    assert keys == {p.stem for p in (FOLDER / "clips").glob("*.mp4")}
    old = previous()
    for before, now in zip(old, (SEEDS, keys, hashes), strict=True):
        assert before.isdisjoint(now)
    strata, by_level, times = Counter(), Counter(), set()
    twins = []
    for j, seed in enumerate(SEEDS):
        camera, tissue, exposure, t90 = design(seed)
        assert reports[j]["seed"] == seed and 6 <= t90 < 8
        times.add(t90)
        strata[camera, tissue > 1, int(12 * (t90 - 6))] += 1
        by_level[camera, tissue, int(2 * (t90 - 6))] += 1
        batch = rows[8*j:8*j+8]
        for i, r in enumerate(batch):
            assert (r["seed"], r["index82"], r["camera81"], r["tissue81"],
                    r["exposure81"], r["T"]) == (
                seed, i, camera, tissue, exposure, None if i % 2 else t90
            )
            assert r["paired82"] == batch[i ^ 1]["key"]
            assert r["arm90"] == base.ARMS[i // 2]
            path = FOLDER / "clips" / (r["key"] + ".mp4")
            assert base.digest(path) == r["sha"]
            if i % 2 and r["sha"] == batch[i-1]["sha"]:
                other = FOLDER / "clips" / (batch[i-1]["key"] + ".mp4")
                assert path.read_bytes() == other.read_bytes()
                assert reports[j]["firstDifference"]["perfusion"][i//2] == round(30*r["start"]) + 301
                twins.append(dict(seed=seed, slots=[i-1, i], sha=r["sha"]))
    assert len(hashes) + len(twins) == len(rows)
    assert len(times) == len(strata) == 96 and set(strata.values()) == {1}
    assert len(by_level) == 32
    assert all(n == (6 if k[1] == 1 else 2) for k, n in by_level.items())
    summary = dict(
        hands=len(SEEDS), videos=len(rows), cells=16, perCell=6,
        gloves=sum(r["glove"] for r in rows[::8]),
        minT90=min(times), maxT90=max(times), durationEdges=[6, 6.5, 7, 7.5, 8],
        independentHandsPerBand=[sum(int(2*(t-6)) == b for t in times) for b in range(4)],
        earlyDifferences=0, pairsByIntervention=384,
        identicalStopPairs=sum(r["indistinguishable"] for r in reports),
        lightPositive=int((np.array([r["avgGainRGB"] for r in reports]) > 0).sum()),
        alignmentImproved=int((np.array([r["alignedErrorRatio"] for r in reports]) < 1).sum()),
        byteIdenticalPairs=twins, details=reports,
    )
    base.atomic(ROOT / "reto.json", rows)
    base.atomic(ROOT / "intervencion.json", summary)
    stamp = dict(
        group="reto", role="estres", hands=96, videos=768, raw=768,
        previousSeeds=len(old[0]), previousKeys=len(old[1]), previousHashes=len(old[2]),
        distinctVideos=len(hashes),
        sha256={name: base.digest(ROOT / name) for name in ("reto.json", "intervencion.json")},
        code={name: base.digest(HERE / name) for name in ("generar.py", "cerrar.py", "entorno.sh")},
    )
    base.atomic(ROOT / "ready.json", stamp)
    base.atomic(HERE / "Sello.json", stamp)
    return rows, summary


def extract():
    if not (ROOT / "perfiles.npz").is_file():
        with patch.object(datos, "CACHE", ROOT.parent), patch.object(
            datos, "read", lambda f: {"estres": {"reto": SEEDS}}
        ):
            datos.baseline("estres")


def verify(rows, summary):
    keys_by_sensor, absent = {}, []
    i = 0
    with np.load(ROOT / "perfiles.npz", allow_pickle=False) as f:
        rgb = f["rgb"]
        assert rgb.shape[1:] == (39, 15, 4)
        assert all(np.isfinite(f[name]).all() and len(f[name]) == len(rgb) for name in ("x", "v", "rgb"))
    for row in rows:
        with np.load(ROOT / "raw" / (row["key"] + ".npz"), allow_pickle=False) as raw:
            assert raw["digest"].item() == row["sha"]
            x = raw["x"].astype("f")
            if not x.size:
                assert float(raw["start"]) == -1
                absent.append(row["seed"])
                continue
            assert x.shape == (39, 150, 4) and np.isfinite(x).all()
            digest = sha256(x.astype("<f4").tobytes()).hexdigest()
            assert keys_by_sensor.setdefault(digest, row["seed"]) == row["seed"]
            np.testing.assert_array_equal(rgb[i, :, :13], x[:, :13])
            for j, region in ((13, slice(127, 135)), (14, slice(135, 150))):
                np.testing.assert_array_equal(rgb[i, :, j], x[:, region].mean(1).astype("e"))
            i += 1
    assert len(rows) == i + len(absent) and len(rgb) == i
    report = {k:v for k,v in summary.items() if k != "details"}
    report.update(
        profiles=i, distinctProfiles=len(keys_by_sensor),
        missing=len(absent), handsWithMissing=len(set(absent)),
        checksums={f:base.digest(ROOT / f) for f in ("registros.json", "perfiles.npz", "ready.json")},
    )
    base.atomic(HERE / "Verificacion.json", report)
    print("Verificado", i, len(keys_by_sensor), len(absent))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wait", action="store_true")
    opt = parser.parse_args()
    while opt.wait and len(list((ROOT / "audit").glob("*.json"))) < 96:
        sleep(3)
    rows, summary = seal()
    extract()
    verify(rows, summary)
