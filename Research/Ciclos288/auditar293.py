"""Integridad, separación y comprobaciones de calidad tras congelar la regla."""

import functools
import hashlib
import json
import operator
from collections import Counter

import numpy as np
from metricas287 import compare, read
from reticula264 import labels, raw
from rutas282 import BUILD

from espacio288 import MASK
from sello292 import ROOT, verify

CACHE = BUILD / "ciclos288"


def crossed():
    result = {}
    for key in ("validation", "dev"):
        y = labels(key)
        ev = dict(np.load(CACHE / (key + ".npz")))
        a, b = (ev[r] for r in ("falange", "halo"))
        assert len(raw(key)) == len(y) == len(a) == len(b)
        band = abs(y - 0.1) < 0.04
        same = band & (abs(a - b) < 0.01)
        wrong = same & ((a - 0.1) * (y - 0.1) < 0) & ((b - 0.1) * (y - 0.1) < 0)
        result[key] = {
            "profiles": len(y),
            "near": int(band.sum()),
            "same": int(same.sum()),
            "wrong": int(wrong.sum()),
            "falseCross": int((wrong & (a < 0.10)).sum()),
            "falseStop": int((wrong & (a > 0.10)).sum()),
            "maeFalange": float(abs(a - y)[band].mean()),
            "maeHalo": float(abs(b - y)[band].mean()),
        }
    return result


def filenames(banks):
    hashes = set()
    for k in banks:
        for r in banks[k]:
            path = CACHE / k / "reto/clips" / (r["key"] + ".mp4")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            assert r["sha"] == digest and digest not in hashes
            hashes.add(digest)
    return len(hashes)


def quality(k, rows):
    # Diferenciar un color no recortado de un parche con registro local fuerte.
    path = CACHE / "lectura" / k
    data = np.load(path / "raw/Aestres.npy", mmap_mode="r")
    records = read(path / "entradas/Aestres.json")
    assert len(records) == len(rows)
    counts = Counter()
    for r, v in zip(records, rows, strict=True):
        assert r["key"] == v["key"]
        if not v["292"]:
            continue
        x = data[r["index"]].astype(float)
        q = np.minimum(x[:1, :, 3], x[1:, :, 3])
        track = (q > 0.01).astype(float) @ MASK[:4].T
        early = (track[:3] >= 0.20).sum(0) >= 2
        late = (track[-6:] >= 0.20).reshape(2, 3, 4).sum(1) >= 2
        ok = int((early & late.all(0)).sum()) >= 3
        counts["measured"] += 1
        counts["support"] += int(ok)
        counts["lowSupportHits"] += int(not ok and compare(v, "292")[0] < 0.5)
        counts["lowSupportMisses"] += int(not ok and compare(v, "292")[0] >= 0.5)
        if v["via"] == "adicional":
            counts["added"] += 1
            counts["addedSupport"] += int(ok)
    return dict(counts)


def pairs(rows):
    table = {(r["seed"], r["slot"]): r for r in rows}
    assert len(table) == len(rows)
    pairs = [(r, table[r["seed"], r["slot"] + 1]) for r in rows if r["T"] is not None]
    assert all(v["T"] is None and r["arm"] == v["arm"] for r, v in pairs)

    def summary(q):
        return {
            "n": len(q),
            **{
                m: sum(int(compare(r, m)[0] < 0.5 and not v[m]) for r, v in q)
                for m in ("244", "286", "292")
            },
        }

    return {
        "all": summary(pairs),
        "movement": summary(
            [(a, b) for a, b in pairs if a["arm"] in ("movimiento", "ambos")]
        ),
        "near": summary([(a, b) for a, b in pairs if 0.1 < b["ceiling"] <= 0.11]),
    }


def main():
    verify()
    banks = {
        k: read(ROOT / "lecturas" / (k + ".json")) for k in ("examen", "confirmacion")
    }
    result = {
        "hashes": filenames(banks),
        "levels": crossed(),
        "support": {k: quality(k, r) for k, r in banks.items()},
        "pairs": pairs(functools.reduce(operator.iadd, banks.values(), [])),
    }
    print(result)
    (ROOT / "Auditoria293.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Activar las aserciones")
    main()
