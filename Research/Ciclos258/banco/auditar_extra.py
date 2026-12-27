"""Cotejar confirmación independiente con el banco primario y su historial."""

import json
from unittest.mock import patch

import familias
from escenas245 import scan
from parejas251 import inspect
from prefijos import get, wait_for, write

from auditar263 import COLUMNS, EXTRA_SEEDS, HERE, HISTORICAL, W, base, history, prior

HOME = W.parent / "confirmacion"
BANK = HOME / "banco"
SEEDS = EXTRA_SEEDS


def exclusion():
    seen = history()
    for name, arms in base.ARMS.items():
        wait_for(lambda name=name: (W / name / "ready.json").exists())
        sums = get(W / name / "ready.json")["sha256"]
        for arm in arms:
            f = W / name / f"{arm}.json"
            assert base.digest(f) == sums[f.name]
            for r in get(f):
                for k, many in zip(COLUMNS, seen, strict=True):
                    many.add(r[k])
    assert len(seen[0]) == HISTORICAL[0] + 240 and len(seen[1]) == HISTORICAL[1] + 1920
    assert seen[0].isdisjoint(SEEDS)
    return seen


def main():
    assert __debug__
    seen = exclusion()
    totals = list(map(len, seen))
    by_seed, by_image = {}, {}
    scan(W, by_seed, by_image, (240, 1920))
    wait_for(lambda: (BANK / "estres/ready.json").exists())
    frames = scan(BANK, by_seed, by_image, (48, 384))
    assert len(by_seed) == len(by_image) == 288
    with patch.object(familias, "W", BANK):
        rows, family = familias.collect("estres")
    assert len(rows) == 384 and {r["seed"] for r in rows} == set(SEEDS)
    assert sorted(family["cameras"].values()) == [12] * 4
    wait_for(
        lambda: (HOME / "Previos.json").exists() and (BANK / "luz/estres.npz").exists()
    )
    with (
        patch.object(base, "W", BANK),
        patch.dict(base.ARMS, {"estres": {"reto": SEEDS}}),
        patch.dict(base.DIM, {"estres": (8, 192)}),
        patch.object(prior, "HERE", HOME),
        patch.object(prior, "W", BANK),
    ):
        report = base.audit("estres", seen)
        prior.compare_inputs({"estres": report})
    ties = inspect("estres", BANK / "estres", 768)
    assert sorted(report["identical"]) == sorted(ties["identical"]["mp4"])
    data = {
        "previous": totals,
        "frames": frames,
        "family": family,
        "inputs": report,
        "pairs": ties,
        "matrix": get(HOME / "Previos.json")["estres"],
    }
    write(
        HERE / "ConfirmacionEntradas.json",
        json.loads(json.dumps(data, allow_nan=False)),
    )
    print("Confirmación adicional verificada sobre 384 MP4 de 48 manos")


if __name__ == "__main__":
    main()
