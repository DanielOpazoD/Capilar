"""Repetición de los fallos tempranos y prueba completa de seguridad en las manos adicionales."""

import os
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from unittest.mock import patch

import cv2 as cv
import torch
from capas66 import save, sha

from banco74 import HERE, HOME, TEST
from base74 import read
from lector_b74 import LectorB74
from luz_temprana74 import Early
from politica_b74 import FROZEN, verify


@lru_cache
def model():
    torch.set_num_threads(1)
    cv.setNumThreads(1)
    return LectorB74()


def source():
    # La segunda regla solo puede retirar cifras adicionales. Repetir cada falla encontrada en 74A.
    for d in read(HERE / "LuzTemprana.json")["cases"]:
        if d["new"]:
            yield (
                "mixto",
                "examen" if d["hand"] < 3241000 else "replica",
                d["hand"],
                d["mode"],
            )
    for i, name in enumerate(TEST):
        for seed in range(3260001 + 1000 * i, 3260061 + 1000 * i):
            for mode in ("pulso", "cromatica"):
                yield "confirmacion", name, seed, mode


def simulate(args):
    group, name, seed, mode = args
    dest = HOME / "contraluz" / f"{seed}-{mode}.json"
    if not dest.exists():
        root = HOME / group / name
        src = root / f"{seed}.json"
        for _ in range(1200):
            if src.exists() and src.stat().st_size:
                break
            time.sleep(3)
        r = read(src)[1]
        p = root / "clips" / (r["key"] + ".mp4")
        assert r["case"] == "parada" and r["T"] is None and sha(p) == r["sha"]
        captures = []

        def make(path):
            f = Early(path, mode, r)
            captures.append(f)
            return f

        with patch.object(cv, "VideoCapture", make):
            row = model().analizar(p)
        if group == "mixto":
            assert row["first74"] and not row["original73"]
        out = {
            version: bool(row[field])
            for version, field in zip(
                ("73B", "74A", "74B"), ("original73", "first74", "event")
            )
        }
        assert out["73B"] <= out["74B"] <= out["74A"]
        save(
            dest,
            dict(
                group=group,
                hand=seed,
                key=r["key"],
                mode=mode,
                frames=max(v.changed for v in captures),
                out=out,
                t90=row["first74"]["t90"] if row["first74"] else None,
                trials=row["simulations"],
                policy=sha(FROZEN),
            ),
        )
    data = read(dest)
    assert data["policy"] == sha(FROZEN)
    return data


if __name__ == "__main__":
    verify()
    (HOME / "contraluz").mkdir(exist_ok=True)
    cases = []
    with ProcessPoolExecutor(int(os.getenv("WORKERS", "2"))) as ex:
        for i, d in enumerate(ex.map(simulate, source())):
            if not i % 20:
                print(i, d["out"], flush=True)
            cases.append(d)
    totals = {}
    for name in ("mixto", "confirmacion"):
        a = [r for r in cases if r["group"] == name]
        totals[name] = dict(
            n=len(a),
            effective=sum(v["frames"] > 0 for v in a),
            **{k: sum(r["out"][k] for r in a) for k in ("73B", "74A", "74B")},
        )
    assert totals["confirmacion"]["n"] == 240
    save(HERE / "Contraluz.json", dict(summary=totals, records=cases))
    print(totals, flush=True)
