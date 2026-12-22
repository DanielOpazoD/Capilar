"""Verificar qué perfiles de la selección 143 comparten mano y recuperación."""

import argparse, hashlib, json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make(base):
    matrix = json.loads((HERE / "matrices.json").read_text())
    fields = base / "ciclos186/z143.npz"
    catalog = base / "ciclos138/143/registros.json"
    challenge = base / "ciclos138/estres/reto.json"
    with np.load(fields, allow_pickle=False) as raw:
        assert (
            hashlib.sha256(raw["x"].tobytes()).hexdigest()
            == matrix["hashes"]["verifica_x"]
        )
        lookup = {v: i for i, v in enumerate(raw["keys"])}
        y = raw["y"]
        seed = raw["seed"]
    assert len(lookup) == 1915
    challenge_rows = json.loads(challenge.read_text())
    assert len(challenge_rows) == 768
    factorial = []
    for start in range(0, len(challenge_rows), 8):
        rows = challenge_rows[start : start + 8]
        assert [r["arm90"] for r in rows] == [
            a for a in ("limpio", "luz", "movimiento", "ambos") for _ in range(2)
        ]
        assert len({r["seed"] for r in rows}) == 1
        ids = [lookup[r["key"]] for r in rows]
        assert all(seed[i] == r["seed"] for i, r in zip(ids, rows))
        assert np.all(y[ids[::2], 0] == 1) and np.all(y[ids[1::2], 0] == 0)
        assert np.all(y[ids[::2], 2] == ids[1::2])
        for a, b in zip(rows[:4], rows[4:]):
            assert (a["motion90"], b["motion90"]) == (False, True)
            assert all(
                a[k] == b[k]
                for k in (
                    "seed",
                    "T",
                    "duration",
                    "pressure",
                    "start",
                    "pre",
                    "release",
                    "law",
                    "mode",
                    "soft",
                    "light90",
                )
            )
        factorial.append(ids)
    slots = {}
    for r in json.loads(catalog.read_text()):
        if r["T"] is None or r["key"] not in lookup:
            continue
        i = lookup[r["key"]]
        assert seed[i] == r["seed"] and abs(r["T"] - y[i, 1]) < 1e-5
        assert r["mode"] == "completa" if r["slot"] in (0, 2) else r["mode"] == "rebote"
        slots.setdefault(r["seed"], {})[r["slot"]] = i
    variants = []
    for s in sorted(slots):
        row = slots[s]
        if set(row) == {0, 2, 6, 7}:
            ids = [row[i] for i in (0, 2, 6, 7)]
            if y[ids[0], 1] > y[ids[1], 1]:
                ids = [ids[j] for j in (1, 0, 3, 2)]
            assert y[ids[0], 1] < y[ids[1], 1] and np.array_equal(
                y[ids[:2], 1], y[ids[2:], 1]
            )
            variants.append(ids)
    assert len(variants) == 95
    unique = np.r_[np.array(factorial)[:, 0], np.array(variants)[:, 0]]
    assert len(np.unique(seed[unique])) == 191
    return dict(
        source=sha(Path(__file__)),
        hashes={p.name: sha(p) for p in (fields, catalog, challenge)},
        factorial=factorial,
        variants=variants,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", type=Path, required=True)
    print(
        json.dumps(make(ap.parse_args().build), separators=(",", ":"), allow_nan=False)
    )
