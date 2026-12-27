"""Verificar aislamiento, prefijos, huellas y alineación de ventanas sin puntuar."""

import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

import auditarCRF168 as crf
import integridad168 as prior
import numpy as np

from generar import W, d, g, s

B = Path(__file__).resolve().parent
ARMS = {"173": s.SETS["173"], "deriva": {"reto": d.SEEDS}, "estres": {"reto": g.SEEDS}}
DIM = {"173": (10, 384), "deriva": (4, 96), "estres": (8, 384)}


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def include_recent(before, cycle, file, integrity_sha, extra_sha, expected, arms_extra):
    previous_root = W.parents[1] / f"ciclos{cycle}"
    folder = B.parents[1] / f"Ciclos{cycle}"
    report = folder / "banco/Integridad.json"
    assert digest(report) == integrity_sha
    record = prior.read(report)
    assert [
        record[k] for k in ("previousSeeds", "previousKeys", "previousHashes")
    ] == list(map(len, before))
    for bank, arms in ARMS.items():
        base = previous_root / "banco" / bank
        ready = base / "ready.json"
        assert digest(ready) == record["banks"][bank]["sha256"]["ready.json"]
        for arm in arms:
            manifest = base / f"{arm}.json"
            assert digest(manifest) == prior.read(ready)["sha256"][manifest.name]
            rows = prior.read(manifest)
            for key, known in zip(("seed", "key", "sha"), before, strict=True):
                known.update(row[key] for row in rows)
    assert list(map(len, before)) == expected
    # Verificar identidad de las películas adicionales sin consumir salidas de lectores.
    old = folder / file
    assert digest(old) == extra_sha
    ids = ("seed", "key", "sha")
    extra = [tuple(row[k] for k in ids) for row in prior.read(old)]
    check = []
    for arm, seeds in arms_extra:
        for seed in seeds:
            manifest = previous_root / "extra" / arm / f"{seed}.json"
            rows = prior.read(manifest)
            assert len(rows) == (10 if arm == "173/prueba" else 8)
            for row in rows:
                assert row["seed"] == seed
                assert (
                    digest(manifest.parent / "clips" / (row["key"] + ".mp4"))
                    == row["sha"]
                )
                check.append(tuple(row[k] for k in ids))
    assert check == extra
    for values, known in zip(zip(*extra), before, strict=True):
        assert known.isdisjoint(values)
        known.update(values)


def history():
    before = prior.history()
    assert list(map(len, before)) == [8442, 63917, 63910]
    for k, groups in ARMS.items():
        home = prior.C / k
        for group in groups:
            f = home / f"{group}.json"
            assert digest(f) == prior.read(home / "ready.json")["sha256"][f.name]
            for row in prior.read(f):
                for col, colset in zip(("seed", "key", "sha"), before, strict=True):
                    colset.add(row[col])
    assert list(map(len, before)) == [8682, 65837, 65830]
    for cycle, expected in [
        (174, (8922, 67757, 67749)),
        (180, (9162, 69677, 69669)),
        (186, (9402, 71597, 71589)),
        (192, (9642, 73517, 73509)),
        (198, (9882, 75437, 75429)),
        (204, (10122, 77357, 77349)),
        (210, (10362, 79277, 79269)),
    ]:
        old_root = W.parents[1] / f"ciclos{cycle}/banco"
        old_record = prior.read(B.parents[1] / f"Ciclos{cycle}/banco/Integridad.json")
        for k, groups in ARMS.items():
            home = old_root / k
            ready = home / "ready.json"
            assert digest(ready) == old_record["banks"][k]["sha256"]["ready.json"]
            for group in groups:
                f = home / f"{group}.json"
                assert digest(f) == prior.read(ready)["sha256"][f.name]
                for row in prior.read(f):
                    for col, colset in zip(("seed", "key", "sha"), before, strict=True):
                        colset.add(row[col])
        assert tuple(map(len, before)) == expected
    paired = B.parents[1] / "Ciclos180/contraste/Manifiesto.json"
    assert (
        digest(paired)
        == "6f8836f9b9525c3869e5f9e0c720490005355b12773a4648ec441963fca2fd46"
    )
    for row in prior.read(paired):
        for col, colset in zip(("seed", "key", "sha"), before, strict=True):
            colset.add(row[col])
    assert list(map(len, before)) == [10410, 79469, 79460]
    for name, checksum, seed_range in [
        (
            "continuo",
            "a555ef4f30d7ef1f82b1495232d7eaaca5c7ac2b1957e3ed471cad215bb55f27",
            range(10100001, 10100145),
        ),
        (
            "continuo/transferencia",
            "0eb9ecfc81330b277930dc4f07757a188daf0935eb7a94cecec7f0ab720747bf",
            range(10101001, 10101049),
        ),
        (
            "contraste",
            "716d08d15fa3f89b06cf0c46edef5f4fbc2aec79c61793b33feb05e43b29b255",
            range(10102001, 10102025),
        ),
    ]:
        f = W.parents[1] / "ciclos192" / name / "Manifiesto.json"
        assert digest(f) == checksum
        rows = prior.read(f)
        assert {r["seed"] for r in rows} == set(seed_range)
        for col, colset in zip(("seed", "key", "sha"), before, strict=True):
            colset.update(r[col] for r in rows)
    assert list(map(len, before)) == [10626, 80381, 80372]
    transfer = W.parents[1] / "ciclos198/transferencia/Manifiesto.json"
    assert (
        digest(transfer)
        == "d989b7f37edca8ccf029b1ebe60f0c408cce209fbe25b56d198677098276a102"
    )
    rows = prior.read(transfer)
    assert len(rows) == 192 and {r["seed"] for r in rows} == set(
        range(10601001, 10601049)
    )
    for col, colset in zip(("seed", "key", "sha"), before, strict=True):
        colset.update(r[col] for r in rows)
    assert list(map(len, before)) == [10674, 80573, 80564]
    transfer = W.parents[1] / "ciclos204/frontera/Manifiesto.json"
    assert (
        digest(transfer)
        == "df18948fbf159794e7946ef3040a9fddc6abc59a3b149bb5372658d6bcbccc5b"
    )
    rows = prior.read(transfer)
    assert len(rows) == 256 and {r["seed"] for r in rows} == set(
        range(11200001, 11200065)
    )
    for col, colset in zip(("seed", "key", "sha"), before, strict=True):
        colset.update(r[col] for r in rows)
    assert list(map(len, before)) == [10738, 80829, 80818]
    variants = prior.read(B.parents[1] / "Ciclos210/banco/Separacion.json")
    for name in ("frontera", "fina", "fuerte"):
        path = W.parents[1] / "ciclos210" / name / "Manifiesto.json"
        assert digest(path) == variants[name + "210"]["manifestSHA256"]
        rows = prior.read(path)
        assert len(rows) == 256 and {r["seed"] for r in rows} == set(
            range(11600001, 11600065)
        )
        for col, colset in zip(("seed", "key", "sha"), before, strict=True):
            colset.update(r[col] for r in rows)
    # Las variantes comparten claves y 56 videos ya estaban a CRF 17.
    assert list(map(len, before)) == [10802, 81085, 81517]
    # Comprobar el 221 contra su propio registro de integridad antes de ampliar el historial.
    old_root = W.parents[1] / "ciclos216/banco"
    old_bank = B.parents[1] / "Ciclos216/banco"
    old_record = prior.read(old_bank / "Integridad.json")
    assert [
        old_record[k] for k in ("previousSeeds", "previousKeys", "previousHashes")
    ] == list(map(len, before))
    for k, groups in ARMS.items():
        home = old_root / k
        ready = home / "ready.json"
        assert digest(ready) == old_record["banks"][k]["sha256"]["ready.json"]
        for group in groups:
            path = home / f"{group}.json"
            assert digest(path) == prior.read(ready)["sha256"][path.name]
            rows = prior.read(path)
            for col, colset in zip(("seed", "key", "sha"), before, strict=True):
                colset.update(r[col] for r in rows)
    assert list(map(len, before)) == [11042, 83005, 83435]
    variants = prior.read(old_bank / "Separacion.json")
    for name in ("frontera", "fina", "fuerte"):
        path = old_root.parent / name / "Manifiesto.json"
        assert digest(path) == variants[name + "216"]["manifestSHA256"]
        rows = prior.read(path)
        assert len(rows) == 128 and {r["seed"] for r in rows} == set(
            range(12000001, 12000033)
        )
        for col, colset in zip(("seed", "key", "sha"), before, strict=True):
            colset.update(r[col] for r in rows)
    assert list(map(len, before)) == [11074, 83133, 83796]
    include_recent(
        before,
        222,
        "Adicional.json",
        "d8fb0723c9bc145cebe6114d3920b78f7055131c791dad8a44054de8d692c776",
        "5e7863216a5a7b81c2cea96988c00afae6b678f0094465370688193d1217497c",
        [11314, 85053, 85715],
        [
            ("173/prueba", range(12400001, 12400017)),
            ("estres/reto", range(12500001, 12500049, 3)),
        ],
    )
    assert list(map(len, before)) == [11346, 85341, 86003]
    include_recent(
        before,
        228,
        "ExtraLotes.json",
        "6604b911a15be55d3a975fc2ae2f72c0fb4e43647d752b0701acc3b67e4b1151",
        "c33cc305a1b5d6de1f66558501edf7df90ff8229e490fc64f100b54f2e14b4f2",
        [11586, 87261, 87923],
        [
            ("173/prueba", range(13400001, 13400033)),
            ("estres/reto", range(13500001, 13500097, 3)),
        ],
    )
    assert list(map(len, before)) == [11650, 87837, 88499]
    current = [
        seed for banks in ARMS.values() for group in banks.values() for seed in group
    ]
    assert len(current) == len(set(current)) == 240 and set(current).isdisjoint(
        before[0]
    )
    doc = (B / "README.md").read_text()
    for banks in ARMS.values():
        for group in banks.values():
            assert f"{group[0]}–{group[-1]}" in doc

    return before


def audit(k, seen):
    folder = W / k
    size, positive = DIM[k]
    rows = []
    duplicates = []
    hashes = {}
    crf.BASE = W
    stats = crf.audit(k)
    for arm, hands in ARMS[k].items():
        data = prior.read(folder / f"{arm}.json")
        assert len(data) == len(hands) * size
        for i, r in enumerate(data):
            seed = hands[i // size]
            j = i % size
            assert (seed, j) == (r["seed"], r["index82"])
            assert digest(folder / arm / "clips" / f"{r['key']}.mp4") == r["sha"]
            if r["sha"] in hashes:
                other = hashes[r["sha"]]
                assert (
                    other["seed"] == seed
                    and r["paired82"] == other["key"]
                    and r["T"] is None
                    and other["T"] is not None
                )
                duplicates.append([seed, other["index82"], j])
            hashes[r["sha"]] = r
            if k == "estres":
                a = prior.read(folder / "audit" / f"{seed}.json")
                assert a["seed"] == seed and r["paired82"] == data[i ^ 1]["key"]
                for kind, v in a["firstDifference"].items():
                    assert min(v) >= a["protectedFrames"][kind]
            if k == "deriva" and j % 2:
                assert r["firstPerfusionDifference168"] >= r["fork"]
            if r.get("protectedFrames82") is not None:
                assert r["firstDifference82"] >= r["protectedFrames82"]
        rows.extend(data)
    for name, old in zip(("seed", "key", "sha"), seen, strict=True):
        values = {r[name] for r in rows}
        assert old.isdisjoint(values)
        old.update(values)
    assert sum(r["T"] is not None for r in rows) == positive
    assert len({r["key"] for r in rows}) == len(rows)
    if k == "deriva":
        cells = Counter(
            (
                r["camera81"],
                r["source168"],
                int(np.searchsorted([6, 8], r["T"], side="right")),
            )
            for r in rows[::4]
        )
        assert len(cells) == 12 and set(cells.values()) == {4}
    if k == "173":
        prior.C = W
        prior.SETS = s.SETS
        prior.design()
    labels = W / "luz" / f"{k}.npz"
    readings = folder / "Lecturas.json"
    rec = prior.read(readings)
    x = np.load(folder / "x.npy", allow_pickle=False)
    assert np.isfinite(x).all() and x.shape[1:] == (38, 244)
    with np.load(labels, allow_pickle=False) as y:
        assert y["keys"].tolist() == [r["key"] for r in rows]
        assert y["valid"].tolist() == [r["idx"] is not None for r in rec]
        assert y["d"].shape == y["canonical"].shape == (len(rows), 38)
        assert y["rgb"].shape == y["rgbCanonical"].shape == (len(rows), 38, 13, 3)
    # Si las dos imágenes completas son idénticas, también deben serlo sus entradas.
    for seed, first, second in duplicates:
        pair = [r for r in rec if r["seed"] == seed and r["slot"] in (first, second)]
        assert len(pair) == 2
        a, b = pair

        def image(row):
            return (
                folder / row["group"] / "clips" / (row["key"] + ".mp4")
            ).read_bytes()

        assert image(a) == image(b) and a["onset"] == b["onset"]
        if a["idx"] is None:
            assert b["idx"] is None
        else:
            assert b["idx"] is not None
            np.testing.assert_array_equal(x[a["idx"]], x[b["idx"]])
    saved = 0
    with np.load(folder / "perfiles.npz", allow_pickle=False) as compact:
        rgb = compact["rgb"]
        assert rgb.shape == (len(x), 39, 15, 4)
        for row, rr in zip(rows, rec, strict=True):
            assert all(rr[a] == row[a] for a in ("key", "T", "start", "seed", "glove"))
            assert rr["slot"] == row["index82"]
            raw = folder / "raw" / (row["key"] + ".npz")
            with np.load(raw, allow_pickle=False) as r:
                assert (
                    r["digest"].item() == row["sha"]
                    and float(r["start"]) == rr["onset"]
                )
                if rr["idx"] is None:
                    assert r["x"].size == 0 and rr["onset"] == -1
                    continue
                assert rr["idx"] == saved
                p = r["x"].astype("f")
                assert p.shape == (39, 150, 4) and np.isfinite(p).all()
                np.testing.assert_array_equal(rgb[saved, :, :13], p[:, :13])
                for zone, region in [(13, slice(127, 135)), (14, slice(135, 150))]:
                    np.testing.assert_array_equal(
                        rgb[saved, :, zone], p[:, region].mean(1).astype("e")
                    )
                saved += 1
    assert saved == len(x)
    # Distribución completa de entradas y pérdidas de seguimiento, sin usar el lector.
    duration = {
        k: {"clips": 0, "missing": 0, "gloved": 0}
        for k in ("control", "under4", "4to6", "6to8", "8plus")
    }
    for r in rec:
        t = r["T"]
        key = (
            "control"
            if t is None
            else ("under4", "4to6", "6to8", "8plus")[
                np.searchsorted([4, 6, 8], t, side="right")
            ]
        )
        duration[key]["clips"] += 1
        duration[key]["missing"] += int(r["idx"] is None)
        duration[key]["gloved"] += int(r["glove"])
    assert duration["control"]["clips"] == len(rows) - positive
    assert sum(r["missing"] for r in duration.values()) == len(rows) - saved
    return {
        "inputByT90": duration,
        "missingByHand": dict(Counter(str(r["seed"]) for r in rec if r["idx"] is None)),
        "missingGlovedClips": sum(r["idx"] is None and bool(r["glove"]) for r in rec),
        "hands": len(rows) // size,
        "videos": len(rows),
        "profiles": saved,
        "positive": positive,
        "identical": duplicates,
        "gloves": sum(int(r["glove"]) for r in rows[::size]),
        "compression": stats,
        "sha256": {
            p.name: digest(p)
            for p in (folder / "x.npy", readings, labels, folder / "ready.json")
        },
        "shaVideos": digest_rows(rows),
    }


def digest_rows(rows):
    return sha256("".join(r["sha"] for r in rows).encode("ascii")).hexdigest()


if __name__ == "__main__":
    assert __debug__
    seen = history()
    numbers = list(map(len, seen))
    print("Historia sin colisiones de semillas", numbers, flush=True)
    if "--diseno" not in sys.argv:
        banks = {k: audit(k, seen) for k in ARMS}
        assert len(seen[0]) == numbers[0] + 240 and len(seen[1]) == numbers[1] + 1920
        results = {
            "previousSeeds": numbers[0],
            "previousKeys": numbers[1],
            "previousHashes": numbers[2],
            "distinctHashes": len(seen[2]) - numbers[2],
            "banks": banks,
        }
        path = B / "Integridad.json"
        if path.exists():
            assert prior.read(path) == json.loads(json.dumps(results))
        else:
            path.write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n")
        print("Alineación y disyunción verificadas", flush=True)
