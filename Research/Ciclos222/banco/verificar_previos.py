"""Alinear cada previo con su banco y cotejar el esquema del 221 sin puntuar."""

from hashlib import sha256
from zipfile import ZipFile

import numpy as np
from numpy.lib.format import read_array_header_1_0, read_magic

from prefijos import BANK, HERE, get, write

ROOT = BANK.parents[1]
PREVIOUS = ROOT.parent / "ciclos216"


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
    """Entradas utilizadas por evaluar221.one, sin llamar a transform ni emit."""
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
        assert np.isfinite(z["atlas"]).all()
        assert np.isfinite(z["signal"]).all()
    return {
        "clips": len(rows),
        "profiles": size,
        "arrays": len(current),
        "sha256": sha256(target.read_bytes()).hexdigest(),
    }


if __name__ == "__main__":
    assert __debug__
    report = {k: check(k) for k in ("173", "deriva", "estres")}
    assert sum(row["clips"] for row in report.values()) == 1920
    write(HERE / "Previos.json", report)
    print("Filas, claves y formatos verificados")
