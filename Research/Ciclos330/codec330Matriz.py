"""Consolidar entradas del lector congelado y conservar las 384 filas, aun sin registro."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

DEST = Path(__file__).resolve().parents[2] / "build/ciclos330/codec"
STORE = DEST / "preparacion"
OUTPUT = DEST / "entradas"


def tracks():
    import extraer314 as ext

    ext.init()
    ext.TRACKS = STORE / "seguimiento" / ext.TOKEN
    ext.TRACKS.mkdir(exist_ok=True, parents=True)


def matrix():
    import extraer314 as ext
    import preparar287 as prep
    from lector316 import batch, missing
    from sello322 import verify

    tracks()
    verify()
    prep.T = STORE
    prep.TRIAL = ["Aestres"]
    path = STORE / "entradas/Aestres.npz"
    if not path.exists():
        prep.prepare("Aestres")
    raw = np.load(STORE / "raw/Aestres.npy", mmap_mode="r")
    archive = json.loads(path.with_suffix(".json").read_text())
    source = json.loads((DEST / "reto.json").read_text())
    assert len(archive) == len(source) == 384
    paths = [None] * len(raw)
    for meta, r in zip(source, archive, strict=True):
        assert all(
            meta[k] == r[k] for k in ("key", "seed", "start", "T", "slot", "contrast")
        )
        i = r["index"]
        if i is not None:
            assert paths[i] is None
            paths[i] = DEST / "reto/clips" / (r["key"] + ".mp4")
    assert all(p and p.is_file() for p in paths)
    with np.load(path, allow_pickle=False) as z:
        a = {
            k: z[k]
            for k in z.files
            if k not in ("target", "g", "stable", "negativeStop")
        }
    assert not (
        {
            "arm",
            "key",
            "format",
            "T",
            "seed",
            "ceiling",
            "slot",
            "contrast",
            "camera",
            "glove",
        }
        & a.keys()
    )
    assert a["profile"].shape == (len(paths), 38, 92) and len(a["geom"]) == len(raw)
    jobs = [paths[i] for i in np.flatnonzero(ext.want(a))]
    with ProcessPoolExecutor(4, initializer=tracks) as pool:
        list(pool.map(ext.run, jobs))
    previous = batch(a, raw, paths, cache=True)
    assert len(previous) == len(raw)
    rows = []
    for meta, r in zip(source, archive, strict=True):
        i = r["index"]
        old = previous[i] if i is not None else missing()
        assert bool(old["244"]) == bool(r["244"])
        if r["244"]:
            assert all(
                abs(old["244"][k] - r["244"][k]) < 1e-5 for k in ("onset", "at", "t90")
            )
        assert not (old.keys() & meta.keys())
        rows.append({**meta, "index": i, **old})
    verify()
    OUTPUT.mkdir(exist_ok=True)
    raw_link = DEST / "raw" / "Aestres.npy"
    if not raw_link.exists():
        raw_link.symlink_to(STORE / "raw/Aestres.npy")
    assert raw_link.resolve() == (STORE / "raw/Aestres.npy")
    tmp = OUTPUT / "Aestres.tmp.npz"
    np.savez(tmp, **a)
    tmp.replace(OUTPUT / "Aestres.npz")
    tmp = OUTPUT / "Aestres.tmp"
    tmp.write_text(json.dumps(rows, allow_nan=False, ensure_ascii=False) + "\n")
    tmp.replace(OUTPUT / "Aestres.json")
    print("Matriz de códecs verificada", len(rows), len(paths), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    matrix()
