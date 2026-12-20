"""Cierre del banco factorial. Solo se leen parámetros de escena y objetivos sintéticos."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from shutil import copyfile

import numpy as np

import luz120
from generar120 import FOLDER, HERE, ROOT, SEEDS, base


def seal(workers):
    rows = [r for s in SEEDS for r in base.read(FOLDER / f"{s}.json")]
    report = [base.read(ROOT / "audit" / f"{s}.json") for s in SEEDS]
    keys = [r["key"] for r in rows]
    assert len(rows) == len(set(keys)) == 768
    # Un cruce y una detención del mismo gemelo pueden codificarse de forma idéntica.
    # Toda repetición debe corresponder exactamente a uno de estos pares auditados.
    twins = []
    for i in range(0, len(rows), 2):
        p, q = rows[i : i + 2]
        if p["sha"] != q["sha"]:
            continue
        assert p["seed"] == q["seed"] == report[i // 8]["seed"]
        assert p["paired82"] == q["key"] and q["paired82"] == p["key"]
        assert p["T"] is not None and q["T"] is None
        assert (
            report[i // 8]["firstDifference"]["perfusion"][(i % 8) // 2]
            == round(30 * p["start"]) + 301
        )
        assert (FOLDER / "clips" / (p["key"] + ".mp4")).read_bytes() == (
            FOLDER / "clips" / (q["key"] + ".mp4")
        ).read_bytes()
        twins.append(
            dict(seed=p["seed"], slots=[p["index82"], q["index82"]], sha=p["sha"])
        )
    assert len({r["sha"] for r in rows}) + len(twins) == len(rows)
    assert (
        set(keys)
        == {p.stem for p in (FOLDER / "clips").glob("*.mp4")}
        == {p.stem for p in (ROOT / "raw").glob("*.npz")}
    )
    assert all(
        r["index82"] == i % 8 and r["seed"] == SEEDS[i // 8] for i, r in enumerate(rows)
    )
    for family, group in (
        ("ciclos90", "simetrico"),
        ("ciclos90", "estres"),
        ("ciclos96", "estres"),
        ("ciclos102", "estres"),
        ("ciclos102", "deriva"),
        ("ciclos108", "estres"),
        ("ciclos108", "deriva"),
        ("ciclos114", "estres"),
        ("ciclos114", "deriva"),
    ):
        hist = base.read(base.HERE.parents[2] / "build" / family / group / "reto.json")
        for k in ("seed", "key", "sha"):
            assert not {r[k] for r in hist}.intersection(r[k] for r in rows)
    strata = Counter(
        (
            r["camera81"],
            r["tissue81"] > 1,
            int(np.searchsorted([4.0, 6.0, 8.0], r["T"], side="right")),
        )
        for r in rows[::8]
    )
    assert len(strata) == 16 and set(strata.values()) == {6}
    assert (
        min(r["T"] for r in rows[::8]) == 1.30
        and max(r["T"] for r in rows[::8]) == 9.50
    )
    # El exportador general espera ready.json. Reservar y publicar la referencia aquí primero.
    luz120.OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(min(2, workers), initializer=base.sim.pool_init) as pool:
        assert luz120.produce(pool, "estres") == len(keys)
    path = luz120.OUT / "estres.npz"
    with np.load(path, allow_pickle=False) as d:
        assert d["keys"].tolist() == keys
        assert d["d"].shape == (768, 38) and d["rgb"].shape == (768, 38, 13, 3)
    ref = ROOT / "referencia.npz"
    if not ref.exists():
        tmp = ROOT / "referencia.part"
        copyfile(path, tmp)
        tmp.replace(ref)
    assert base.digest(ref) == base.digest(path)
    base.atomic(ROOT / "reto.json", rows)
    summary = dict(
        hands=96,
        videos=768,
        cells=16,
        perCell=6,
        gloves=sum(r["glove"] for r in rows[::8]),
        earlyDifferences=0,
        pairsByIntervention=384,
        identicalStopPairs=sum(r["indistinguishable"] for r in report),
        lightPositive=int((np.array([r["avgGainRGB"] for r in report]) > 0).sum()),
        alignmentImproved=int(
            (np.array([r["alignedErrorRatio"] for r in report]) < 1).sum()
        ),
        byteIdenticalPairs=twins,
        details=report,
    )
    base.atomic(ROOT / "intervencion.json", summary)
    stamp = dict(
        group="reto",
        hands=96,
        videos=768,
        raw=768,
        referenceShape=[768, 38],
        rgbShape=[768, 38, 13, 3],
        role="estres",
        sha256={
            f: base.digest(ROOT / f)
            for f in ("referencia.npz", "reto.json", "intervencion.json")
        },
        code={
            f: base.digest(HERE / f)
            for f in ("generar120.py", "cierre120.py", "luz120.py", "entorno.sh")
        },
        source90={
            f: base.digest(base.HERE / f)
            for f in ("estres90.py", "auditar90.py", "entorno.sh")
        },
    )
    base.atomic(ROOT / "ready.json", stamp)
    base.atomic(HERE / "Sello.json", stamp)
    print("READY", stamp, flush=True)
