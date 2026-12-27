"""Alinear cada previo con su banco y cotejar el esquema del 233 sin puntuar."""

import sys
from hashlib import sha256
from zipfile import ZipFile

import numpy as np
from numpy.lib.format import read_array_header_1_0, read_magic

from prefijos import BANK, HERE, get, write

ROOT = BANK.parents[1]
PREVIOUS = ROOT.parent / "ciclos228"


def schema(path):
    """Leer solo cabeceras de los NPY y verificar integridad del ZIP."""
    shapes = {}
    with ZipFile(path) as z:
        assert z.testzip() is None
        for name in z.namelist():
            assert name.endswith(".npy") and name not in shapes
            with z.open(name) as f:
                assert read_magic(f) == (1, 0)
                shape, order, dtype = read_array_header_1_0(f)
                assert not dtype.hasobject
                assert (
                    f.tell() + dtype.itemsize * np.prod(shape)
                    == z.getinfo(name).file_size
                )
                shapes[name] = (shape, order, dtype)
    rows = shapes["keys.npy"][0][0]
    assert rows > 0 and all(shape[0] == rows for shape, _, _ in shapes.values())
    return {k: (s[1:], order, dt) for k, (s, order, dt) in shapes.items()}, rows


def contract_one(folder, rows):
    """Entradas utilizadas por evaluar233.one, sin llamar a transform ni emit."""
    records = get(folder / "Lecturas.json")
    for r, q in zip(rows, records, strict=True):
        for key in ("key", "seed", "T", "start", "slot", "idx", "onset"):
            assert r[key] == q[key]
        if r["idx"] is not None:
            assert np.isfinite(q["onset"])
            assert "accepted" in q["diagnostic"]["anatomy"]
    if folder.name == "estres":
        clips = get(folder / "reto.json")
        assert [r["key"] for r in records] == [r["key"] for r in clips]
        assert all(np.isfinite(r["tissue81"]) for r in clips)


def validate_inputs(batch):
    # No pueden entrar NaN o inf aunque estén en canales distintos del atlas.
    for name in batch:
        if name == "keys":
            continue
        a = batch[name]
        assert a.dtype.kind in "bifu" and np.isfinite(a).all(), name
        if name in ("posterior", "clean", "gpu", "simple", "dense"):
            assert a.shape[1:] == (39,) and (a >= 0).all() and (a <= 1).all(), name
            np.testing.assert_allclose(a.sum(1), 1.0, atol=1e-6, rtol=0.0)


def replay(folder, atlas, valid):
    # Reconstruir de nuevo, en lotes de tamaño distinto al usado al generar los previos.
    for cycle in (174, 180, 186):
        path = str(HERE.parents[1] / f"Ciclos{cycle}")
        if path not in sys.path:
            sys.path.insert(0, path)
    from atlas181 import detail
    from datos186 import transform

    assert atlas.shape == (len(valid), 38, 192)
    identity = sha256()
    for index in range(0, len(valid), 17):
        raw = []
        for r in valid[index : index + 17]:
            with np.load(folder / "raw" / (r["key"] + ".npz"), allow_pickle=False) as f:
                raw.append(f["x"])
        current = detail(np.stack(raw))
        np.testing.assert_array_equal(current, atlas[index : index + len(raw)])
        features = transform(current)
        assert features.shape == (len(raw), 38, 92) and np.isfinite(features).all()
        identity.update(features.tobytes())
    return identity.hexdigest()


def check(group):
    folder = ROOT / "banco" / group
    target = ROOT / f"previo{group}.npz"
    contract, _ = schema(PREVIOUS / target.name)
    current, size = schema(target)
    assert current == contract and len(current) == 24
    rows = get(folder / "registros.json")
    contract_one(folder, rows)
    valid = [x for x in rows if x["idx"] is not None]
    assert len(valid) == size and all(i == x["idx"] for i, x in enumerate(valid))
    assert np.load(folder / "x.npy", mmap_mode="r").shape == (size, 38, 244)
    with np.load(target, allow_pickle=False) as z:
        assert z["keys"].tolist() == [x["key"] for x in valid]
        validate_inputs(z)
        profile_sha = replay(folder, z["atlas"], valid)
    return {
        "clips": len(rows),
        "profiles": size,
        "arrays": len(current),
        "sha256": sha256(target.read_bytes()).hexdigest(),
        "observed92SHA256": profile_sha,
    }


if __name__ == "__main__":
    assert __debug__
    report = {k: check(k) for k in ("173", "deriva", "estres")}
    assert sum(row["clips"] for row in report.values()) == 1920
    write(HERE / "Previos.json", report)
    print("Filas, claves y formatos verificados")
