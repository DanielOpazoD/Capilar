"""Comprobar la disjunción y el diseño del examen 257 antes de puntuar."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import auditar as base
import auditar245 as prior
import prefijos

from generar import W

HERE = Path(__file__).resolve().parent
INTEGRITY245 = "255c33d5db6963b6e98a85005db06e4457fa060dd76be1541ff6ccb60dc73a8b"
INTEGRITY251 = "994262f6f5c1f0afd150ad6d786e783bcace8ec2eb929a7ee47f9dbf7fa11f36"
CONFIRMATION251 = "a8f0287587c47bedec3144896874ba50a9d3febc52cb3cb2dfbeed8490c99ddc"
HISTORICAL = (12482, 94557, 95216)
EXTRA_SEEDS = range(17400001, 17400049)
COLUMNS = ("seed", "key", "sha")
SLOW = {"173": 64, "deriva": 32, "estres": 384}


def add_bank(seen, cycle, integrity):
    """Verificar el registro congelado antes de ampliar el conjunto de exclusiones."""
    path = HERE.parents[1] / f"Ciclos{cycle}/banco/Integridad.json"
    assert base.digest(path) == integrity
    report = prefijos.get(path)
    assert [
        report[k] for k in ("previousSeeds", "previousKeys", "previousHashes")
    ] == list(map(len, seen))
    old = W.parents[1] / f"ciclos{cycle}/banco"
    initial = len(seen[2])
    for group, arms in base.ARMS.items():
        folder = old / group
        stamp = report["banks"][group]
        assert base.digest(folder / "ready.json") == stamp["sha256"]["ready.json"]
        hashes = prefijos.get(folder / "ready.json")["sha256"]
        rows = []
        for arm in arms:
            manifest = folder / f"{arm}.json"
            assert base.digest(manifest) == hashes[manifest.name]
            for r in prefijos.get(manifest):
                assert (
                    base.digest(folder / arm / "clips" / (r["key"] + ".mp4"))
                    == r["sha"]
                )
                rows.append(r)
        assert (
            len(rows) == stamp["videos"]
            and base.digest_rows(rows) == stamp["shaVideos"]
        )
        for field, known in zip(COLUMNS, seen, strict=True):
            values = {r[field] for r in rows}
            assert known.isdisjoint(values)
            known.update(values)
    assert len(seen[2]) - initial == report["distinctHashes"]


def add_confirmation(seen, cycle, signature):
    archive = HERE.parents[1] / f"Ciclos{cycle}/banco/ConfirmacionEntradas.json"
    assert base.digest(archive) == signature
    report = prefijos.get(archive)
    assert list(map(len, seen)) == report["previous"]
    folder = W.parents[1] / f"ciclos{cycle}/confirmacion/banco/estres"
    ready = folder / "ready.json"
    assert base.digest(ready) == report["inputs"]["sha256"]["ready.json"]
    path = folder / "reto.json"
    assert base.digest(path) == prefijos.get(ready)["sha256"]["reto.json"]
    rows = prefijos.get(path)
    assert len(rows) == 384 and base.digest_rows(rows) == report["inputs"]["shaVideos"]
    for row in rows:
        assert base.digest(folder / "reto/clips" / (row["key"] + ".mp4")) == row["sha"]
    for key, known in zip(COLUMNS, seen, strict=True):
        values = {r[key] for r in rows}
        assert known.isdisjoint(values)
        known.update(values)


def history():
    assert (
        __debug__
        and W == HERE.parents[2] / "build/ciclos252/banco" == base.W == prior.W
    )
    with patch.object(base, "B", HERE):
        seen = base.history()
        base.include_recent(
            seen,
            234,
            "Extra.json",
            prior.INTEGRITY,
            prior.EXTRA,
            [11890, 89757, 90418],
            [
                ("173/prueba", range(14400001, 14400033)),
                ("estres/reto", range(14500001, 14500097, 3)),
            ],
        )
    assert prior.duplicate() == [14500025, 0, 1]
    add_bank(seen, 240, INTEGRITY245)
    add_bank(seen, 246, INTEGRITY251)
    add_confirmation(seen, 246, CONFIRMATION251)
    assert tuple(map(len, seen)) == HISTORICAL
    seeds = [s for arms in base.ARMS.values() for many in arms.values() for s in many]
    assert len(seeds) == len(set(seeds)) == 240 and seen[0].isdisjoint(seeds)
    assert set(EXTRA_SEEDS).isdisjoint(seeds) and seen[0].isdisjoint(EXTRA_SEEDS)
    return seen


def families():
    prefijos.HERE = HERE
    prefijos.BANK = W / "estres"
    import familias

    assert familias.HERE == HERE and familias.W == W

    def report(path, data):
        if path.name == "Separacion.json":
            for block in data.values():
                block["overlapWith257"] = block.pop("overlapWith239")
        prefijos.write(path, data)

    with patch.object(familias, "write", report):
        familias.main()


def main():
    assert __debug__
    seen = history()
    print("Exclusiones verificadas", HISTORICAL, flush=True)
    if "--diseno" in sys.argv:
        return
    families()
    banks = {k: base.audit(k, seen) for k in base.ARMS}
    with patch.object(prior, "HERE", HERE):
        prior.compare_inputs(banks)
    assert {k: a["inputByT90"]["6to8"]["clips"] for k, a in banks.items()} == SLOW
    assert sum(r["positive"] for r in banks.values()) == 864
    assert sum(r["videos"] for r in banks.values()) == 1920
    assert len(seen[0]) == HISTORICAL[0] + 240 and len(seen[1]) == HISTORICAL[1] + 1920
    result = {
        "previousSeeds": HISTORICAL[0],
        "previousKeys": HISTORICAL[1],
        "previousHashes": HISTORICAL[2],
        "distinctHashes": len(seen[2]) - HISTORICAL[2],
        "banks": banks,
        "integrity251": INTEGRITY251,
        "confirmation251": CONFIRMATION251,
    }
    prefijos.write(
        HERE / "Integridad.json", json.loads(json.dumps(result, allow_nan=False))
    )
    print(
        "240 manos y 1920 MP4 comprobados, incluidas 480 recuperaciones de 6 a menos de 8 s"
    )


if __name__ == "__main__":
    main()
