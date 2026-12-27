"""Separación del 245 frente a los datos del 239 y su extensión temporal."""

import json
import sys
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

import auditar as previous
import numpy as np
import prefijos

from generar import W

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "Ciclos234"
EXTRA = "eb166cc3f8d6d00bafdb2e30c3602d5d304bc4427a01e3f428fc55583265caaa"
INTEGRITY = "e3ee9bfb7203e0f5719e944a20f60a2091850d7dfc30fdec257c89a3f2d48fd2"


def history():
    assert W == HERE.parents[2] / "build/ciclos240/banco" == previous.W
    with patch.object(previous, "B", HERE):
        before = previous.history()
        previous.include_recent(
            before,
            234,
            "Extra.json",
            INTEGRITY,
            EXTRA,
            [11890, 89757, 90418],
            [
                ("173/prueba", range(14400001, 14400033)),
                ("estres/reto", range(14500001, 14500097, 3)),
            ],
        )
    assert list(map(len, before)) == [11954, 90333, 90993]
    seeds = [
        seed
        for group in previous.ARMS.values()
        for series in group.values()
        for seed in series
    ]
    assert len(set(seeds)) == len(seeds) == 240 and before[0].isdisjoint(seeds)
    return before


def duplicate():
    # El histórico ya incluye las 576 claves. Una pareja comparte el MP4 completo.
    records = prefijos.get(OLD / "Extra.json")
    assert len(records) == 576 and len({r["key"] for r in records}) == 576
    by_sha = defaultdict(list)
    for row in records:
        by_sha[row["sha"]].append((row["seed"], row["key"]))
    assert len(by_sha) == 575
    (pair,) = [v for v in by_sha.values() if len(v) > 1]
    (seed, k1), (seed2, k2) = pair
    assert seed == seed2 and k1 != k2
    folder = "173/prueba" if seed < 14500000 else "estres/reto"
    base = W.parents[1] / "ciclos234/extra" / folder
    rows = {r["key"]: r for r in prefijos.get(base / f"{seed}.json")}
    assert rows[k2]["paired82"] == k1
    assert (base / "clips" / f"{k1}.mp4").read_bytes() == (
        base / "clips" / f"{k2}.mp4"
    ).read_bytes()
    return [seed, rows[k1]["index82"], rows[k2]["index82"]]


def families():
    prefijos.HERE = HERE
    prefijos.BANK = W / "estres"
    import familias

    assert familias.W == W and familias.HERE == HERE

    def report(path, data):
        if path.name == "Separacion.json":
            for block in data.values():
                block["overlapWith245"] = block.pop("overlapWith239")
        prefijos.write(path, data)

    with patch.object(familias, "write", report):
        familias.main()


def compare_inputs(banks):
    """La identidad del archivo tiene que extenderse a todas las entradas numéricas."""
    matrices = prefijos.get(HERE / "Previos.json")
    for k, bank in banks.items():
        path = W.parent / f"previo{k}.npz"
        assert previous.digest(path) == matrices[k]["sha256"]
        assert bank["profiles"] == matrices[k]["profiles"]
        if not bank["identical"]:
            continue
        rows = prefijos.get(W / k / "Lecturas.json")
        index = {(r["seed"], r["slot"]): r["idx"] for r in rows}
        with np.load(path, allow_pickle=False) as batch:
            for seed, first, second in bank["identical"]:
                i, j = index[seed, first], index[seed, second]
                if i is None or j is None:
                    assert i is j is None
                    continue
                assert batch["keys"][i] != batch["keys"][j]
                for name in batch.files:
                    if name != "keys":
                        a, b = batch[name][[i, j]]
                        np.testing.assert_array_equal(a, b, err_msg=name)


def main():
    assert __debug__ and previous.B == OLD / "banco"
    seen = history()
    totals = list(map(len, seen))
    pair = duplicate()
    print("Historia validada", totals, "Par adicional idéntico", pair, flush=True)
    if "--diseno" in sys.argv:
        return
    families()
    banks = {k: previous.audit(k, seen) for k in previous.ARMS}
    compare_inputs(banks)
    assert len(seen[0]) == totals[0] + 240 and len(seen[1]) == totals[1] + 1920
    result = {
        "previousSeeds": totals[0],
        "previousKeys": totals[1],
        "previousHashes": totals[2],
        "distinctHashes": len(seen[2]) - totals[2],
        "banks": banks,
        "extra239": {
            "manifestSHA256": EXTRA,
            "clips": 576,
            "distinctHashes": 575,
            "duplicate": pair,
        },
    }
    # En JSON los niveles de compresión se guardan como claves de texto.
    normalized = json.loads(json.dumps(result, allow_nan=False))
    prefijos.write(HERE / "Integridad.json", normalized)
    print("240 manos y 1920 MP4 verificados", flush=True)


if __name__ == "__main__":
    main()
