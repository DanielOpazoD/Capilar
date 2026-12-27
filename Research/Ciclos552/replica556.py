"""Correr la comparación secundaria. Se guardan todas las decisiones antes de evaluar."""

import json
import sys
import time
from unittest.mock import patch

import numpy as np

import campos552 as c
from archivo556 import clip_base, prior
from historico556 import SEEDS, archive, full
from matrices552 import prepared, read, times
from nivel552 import truncate
from politica556 import digest, verify
from respaldo556 import NEW
from sensibilidad556 import dual
from verdad556 import truth

FILES = [
    "Replica556.md",
    "banco556.py",
    "respaldo556.py",
    "replica556.py",
    "sensibilidad556.py",
    "Sello556.json",
]
LOCK = c.HERE / "SelloR556.json"


def manifest():
    return {k: digest(c.HERE / k) for k in FILES}


def predict(block):
    data = []
    for s in block:
        x, raw, _, _ = read(s)
        z, ab, m = prepared(s)
        short, b = clip_base(x, raw, np.full(9, 2.0))
        data.append((short, b, z, ab, m))
    stack = list(zip(*data))
    x, r, z, a = [np.concatenate(seq) for seq in stack[:4]]
    m = sum(stack[4], [])
    base = prior(x, r, a, m)
    return dual(truncate(z, np.full(len(z), 2.0)), a, m, base)


def register(name, seeds):
    folder = c.WORK / "respaldo" / name
    folder.mkdir(exist_ok=True)
    files = []
    for i in range(0, len(seeds), 8):
        path = folder / f"b{i}.npz"
        block = seeds[i : i + 8]
        for _ in range(300):
            if all((c.WORK / f"mapas/{s}.npz").is_file() for s in block):
                break
            time.sleep(5)
        if not path.exists():
            np.savez_compressed(path, **predict(block))
        files.append(path)
        print(name, i + len(block), flush=True)
    hashes = {p.name: digest(p) for p in files}
    (folder / "firma.json").write_text(json.dumps(hashes))
    parts = []
    for p in files:
        with np.load(p, allow_pickle=False) as z:
            parts.append({k: z[k] for k in z.files})
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def audit(name, seeds, a):
    if name == "nuevas":
        for _ in range(360):
            if all((c.WORK / f"respaldo/masks/{s}.npz").is_file() for s in seeds):
                break
            time.sleep(4)
    z, ab, rows = zip(*(prepared(s) for s in seeds))
    hands = np.repeat(seeds, 9)
    m = sum(rows, [])
    d = dict(hands=hands, m=m, ab=np.concatenate(ab))
    b = truth(d, "2")
    gap = np.array([r["onset"] - times(s)[0] for r, s in zip(m, hands)])
    assert np.all(a["end"] <= 2.00001)
    if name == "archivo":
        with np.load(c.HERE / "Memoria556.npz") as f:
            np.testing.assert_allclose(
                a["original"], f["p"][:, 2], equal_nan=True, atol=2e-5
            )
    retained = {
        k: b[k]
        for k in ("case", "y", "control", "core", "anatomy", "light", "crf", "Tlimit")
    }
    np.savez_compressed(
        c.HERE / f"Replica-{name}.npz", seed=hands, delta=gap, **a, **retained
    )


if __name__ == "__main__":
    verify()
    if sys.argv[1] == "sellar":
        with LOCK.open("x") as f:
            json.dump(manifest(), f, indent=2)
    else:
        from verificacion550 import validate

        validate()
        assert json.loads(LOCK.read_text()) == manifest()
        for name in sys.argv[1:]:
            if name == "archivo":
                with (
                    patch.object(c, "folder", archive),
                    patch("matrices552.full", full),
                    patch("verdad556.full", full),
                ):
                    audit(name, SEEDS, register(name, SEEDS))
            else:
                seeds = {
                    "nuevas": list(NEW),
                    "anteriores": sum(
                        [c.SETS[k] for k in ("control", "replica", "lentos", "pausa")],
                        [],
                    ),
                }[name]
                audit(name, seeds, register(name, seeds))
