"""Buscar repeticiones exactas de perfiles observables sin consultar predicciones."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from time import sleep

import numpy as np

from sets168 import C

HERE = Path(__file__).resolve().parent


def historical():
    for family in (84, 90, 96, 102, 108, 114, 120, 126, 132, 138, 144, 150, 156, 162):
        root = C.parent / f"ciclos{family}"
        for bank in (
            range(family, family + 6)
            if family < 108
            else (109, 110, 111, 113)
            if family == 108
            else (119,)
            if family == 114
            else (125,)
            if family == 120
            else (131,)
            if family == 126
            else (137,)
            if family == 132
            else (143,)
            if family == 138
            else (149,)
            if family == 144
            else (155,)
            if family == 150
            else (161,)
            if family == 156
            else (167,)
        ):
            yield root / str(bank)
        for bank in {
            90: ("simetrico", "estres"),
            96: ("estres",),
            102: ("deriva", "estres"),
            108: ("deriva", "estres"),
            114: ("deriva", "estres"),
            120: ("deriva", "estres"),
            126: ("deriva", "estres"),
            132: ("deriva", "estres"),
            138: ("deriva", "estres"),
            144: ("deriva", "estres", "replica/estres"),
            150: ("deriva", "estres"),
            156: ("deriva", "estres"),
            162: ("deriva", "estres"),
        }.get(family, ()):
            yield root / bank


def collect(folder):
    groups = defaultdict(list)
    total = 0
    for path in sorted((folder / "raw").glob("*.npz")):
        # No cargar la clave event del archivo.
        with np.load(path, allow_pickle=False) as f:
            x = f["x"]
        if x.size == 0:
            continue
        assert x.shape == (39, 150, 4)
        total += 1
        groups[sha256(x.astype("<f4").tobytes(order="C")).hexdigest()].append(path.stem)
    assert total > 0, folder
    return total, groups


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    ap = argparse.ArgumentParser()
    ap.add_argument("--wait", action="store_true")
    opt = ap.parse_args()
    earlier = set()
    count = 0
    for folder in historical():
        n, g = collect(folder)
        earlier.update(g)
        count += n
    result = dict(previousProfiles=count, previousDistinct=len(earlier), banks={})
    print(count, len(earlier), flush=True)
    for bank in ("deriva", "173", "estres"):
        root = C / bank
        while opt.wait and not (root / "ready.json").exists():
            sleep(5)
        assert (root / "ready.json").exists()
        n, g = collect(root)
        manifest = {}
        for arm in ["prueba", "testigo"] if bank == "173" else ["reto"]:
            for r in json.loads((root / (arm + ".json")).read_text()):
                manifest[r["key"]] = r
        repeated = []
        for group in g.values():
            if len(group) < 2:
                continue
            rows = [manifest[k] for k in group]
            assert len({r["seed"] for r in rows}) == 1
            repeated.append(
                dict(
                    seed=rows[0]["seed"],
                    slots=sorted(r["index82"] for r in rows),
                    equalMP4=len({r["sha"] for r in rows}) == 1,
                    differentOutcome=len({r["T"] for r in rows}) > 1,
                )
            )
        assert earlier.isdisjoint(g)
        earlier.update(g)
        result["banks"][bank] = dict(
            profiles=n, distinct=len(g), reusedAcrossBanks=0, withinHand=repeated
        )
        print(bank, n, len(g), len(repeated), flush=True)
    (HERE / "Perfiles.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
