"""Verificación de 358R y de las ambigüedades de codificación de la repetición."""

import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from serie342 import init

from banco354 import HERE
from lector358r import analyze, verify
from preparar355 import ready
from puntuacion358 import read
from reserva358 import REPLAY


def collisions():
    by = defaultdict(list)
    for path in sorted((REPLAY / "meta").glob("*.json")):
        for r in json.loads(path.read_text()):
            by[r["sha"]].append(
                {
                    k: r[k]
                    for k in (
                        "key",
                        "seed",
                        "case",
                        "T",
                        "limit",
                        "light",
                        "feed",
                        "crf",
                    )
                }
            )
    assert sum(len(g) for g in by.values()) == 640
    hits = {}
    for sha, g in by.items():
        if len(g) == 1:
            continue
        files = {(REPLAY / "clips" / (r["key"] + ".mp4")).read_bytes() for r in g}
        assert len(files) == 1 and sha256(next(iter(files))).hexdigest() == sha
        assert len({r["feed"] for r in g}) == len(g)
        hits[sha] = g
    (HERE / "Colisiones358R.json").write_text(json.dumps(hits, indent=2) + "\n")


def verify_one(r):
    p = REPLAY / "clips" / (r["key"] + ".mp4")
    assert sha256(p.read_bytes()).hexdigest() == r["sha"]
    d = 0.0
    for m, v in zip(("base", "principal", "revision"), analyze(p), strict=True):
        assert bool(v) == bool(r[m + "_t"]), r["key"]
        if v:
            assert v["side"] == int(r[m + "_side"])
            d = max(d, *(abs(v[k] - float(r[m + "_" + k])) for k in ("t", "at")))
    assert d < 0.0001
    return {
        "key": r["key"],
        "maxError": d,
        "emitted": bool(r["revision_t"]),
        "added": bool(r["revision_t"] and not r["base_t"]),
    }


if __name__ == "__main__":
    verify()
    collisions()
    out = []
    with ProcessPoolExecutor(8, initializer=init) as pool:
        for tag in ("Control", "Transferencia"):
            ready(HERE / (tag + "358R.csv"))
            rr = read(tag + "358R.csv")
            assert len(rr) == 320
            # Releer todas las admisiones de cualquiera de los tres lectores y
            # una muestra sistemática de las abstenciones, incluidas las colisiones.
            part = [
                r
                for i, r in enumerate(rr)
                if i % 17 == 0
                or r["seed"] == "28406014"
                or any(r[k + "_t"] for k in ("base", "principal", "revision"))
            ]
            out.extend(pool.map(verify_one, part))
            print(tag, len(out), flush=True)
    verify()
    (HERE / "Paridad358R.json").write_text(json.dumps(out, indent=2) + "\n")
