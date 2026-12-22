"""Comprobar la disjunción y el diseño del examen 287 antes de puntuar."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import auditar as base
import auditar245 as prior
import prefijos
from auditar257 import add_bank, add_confirmation

from generar import W

HERE = Path(__file__).resolve().parent
INTEGRITY245 = "255c33d5db6963b6e98a85005db06e4457fa060dd76be1541ff6ccb60dc73a8b"
INTEGRITY251 = "994262f6f5c1f0afd150ad6d786e783bcace8ec2eb929a7ee47f9dbf7fa11f36"
CONFIRMATION251 = "a8f0287587c47bedec3144896874ba50a9d3febc52cb3cb2dfbeed8490c99ddc"
INTEGRITY257 = "0e9db14e22d9b387196b75189c95eebb9265be23a2addf1665d6ebe7086cd238"
CONFIRMATION257 = "2ac3cfa7e17f6655f73d9f9cbbb4e47ef1dcff15e262bd3f47c4e94da815856e"
INTEGRITY263 = "9c3e036416389fc76042284d0af48db0a1072ba5b71f82a3c7cc8c108d2745ce"
CONFIRMATION263 = "810c5a023a59f594680a06a208c3dd560e3d46032f6d4af5433b9d6f934060ed"
INTEGRITY269 = "37593e824d1f4e72456ae15c64197654f1bb5fa2846262e8c70b29b52f3abe3f"
CONFIRMATION269 = "93db0607b8b00ec4fd40ff5b65b109f9988b34d555ca394bb8a16395b1b7ec3c"
INTEGRITY275 = "d54b5e9eaab152058d03a19df3a9d4265beaba21a934aaf90c3487525f8a845d"
CONFIRMATION275 = "21bc826fa0f55dd12f3a702600d7080c2abc194db63ccd2df1de49192b3819ad"
INTEGRITY281 = "ac411b9252945075037768ecf063a6b4ae211750c739396a6b8826f692638de5"
CONFIRMATION281 = "818073a1018d31a401641fdd00251ec07aeff8cb3666554878754531dfcfc076"
HISTORICAL = (13922, 106077, 106734)
EXTRA_SEEDS = range(22400001, 22400049)
COLUMNS = ("seed", "key", "sha")
SLOW = {"173": 64, "deriva": 32, "estres": 384}


def history():
    assert (
        __debug__
        and W == HERE.parents[2] / "build/ciclos282/banco" == base.W == prior.W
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
    add_bank(seen, 252, INTEGRITY257)
    add_confirmation(seen, 252, CONFIRMATION257)
    add_bank(seen, 258, INTEGRITY263)
    add_confirmation(seen, 258, CONFIRMATION263)
    add_bank(seen, 264, INTEGRITY269)
    add_confirmation(seen, 264, CONFIRMATION269)
    add_bank(seen, 270, INTEGRITY275)
    add_confirmation(seen, 270, CONFIRMATION275)
    add_bank(seen, 276, INTEGRITY281)
    add_confirmation(seen, 276, CONFIRMATION281)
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
                block["overlapWith287"] = block.pop("overlapWith239")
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
        "integrity281": INTEGRITY281,
        "confirmation281": CONFIRMATION281,
    }
    prefijos.write(
        HERE / "Integridad.json", json.loads(json.dumps(result, allow_nan=False))
    )
    print(
        "240 manos y 1920 MP4 comprobados, incluidas 480 recuperaciones de 6 a menos de 8 s"
    )


if __name__ == "__main__":
    main()
