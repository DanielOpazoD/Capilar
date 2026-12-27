"""Entrada experimental común. La política y los pesos de 334R se conservan."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
from lector334 import complete, missing
from lector334r import analyze, check, display
from respaldo334 import PARAM, apply
from senal331 import optical

from simulador338 import CLIPS, ROOT, B

BASE = "334R"
STORE = B / "preparacion"
SEAL = ROOT / "Sello339.json"


def guard():
    if not __debug__:
        raise ValueError("Activar aserciones")
    check()
    names = [
        "Perfil336.json",
        "Protocolo.md",
        "camara337.py",
        "calibrar336.py",
        "simulador338.py",
        "perfiles339.py",
        "base339.py",
        "entorno.sh",
        "escena.sh",
        "perfiles339.sh",
        "../Ciclos330/lector334r.py",
        "../Ciclos330/SelloReplica.json",
    ]
    return {k: sha256((ROOT / k).read_bytes()).hexdigest() for k in names}


def verify():
    if guard() != json.loads(SEAL.read_text()):
        raise ValueError("La referencia experimental cambió")


def tracks():
    import extraer314 as ext

    ext.init()
    ext.TRACKS = STORE / "seguimiento" / ext.TOKEN
    ext.TRACKS.mkdir(exist_ok=True, parents=True)


def matrix():
    import extraer314 as ext
    import preparar287 as prep
    from lector316 import batch

    tracks()
    prep.T = STORE
    prep.TRIAL = ["Aestres"]
    path = STORE / "entradas/Aestres.npz"
    if not path.exists():
        prep.prepare("Aestres")
    raw = np.load(STORE / "raw/Aestres.npy", mmap_mode="r")
    archive = json.loads(path.with_suffix(".json").read_text())
    manifest = json.loads((STORE / "banco/estres/reto.json").read_text())
    assert len(archive) == len(manifest) == 850
    paths = [None] * len(raw)
    for meta, r in zip(manifest, archive, strict=True):
        assert meta["key"] == r["key"] and r["T"] is None and not r["start"]
        i = r["index"]
        movie = CLIPS / (r["key"] + ".mp4")
        assert sha256(movie.read_bytes()).hexdigest() == meta["sha"]
        if i is not None:
            assert paths[i] is None
            paths[i] = movie
    assert all(paths)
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
    jobs = [paths[i] for i in np.flatnonzero(ext.want(a))]
    print("Seguimiento", len(jobs), len(paths), flush=True)
    with ProcessPoolExecutor(4, initializer=tracks) as pool:
        list(pool.map(ext.run, jobs))
    previous = batch(a, raw, paths, cache=True)
    prior = [{k: r[k] for k in ("244", "316")} for r in previous]
    base = complete(optical(a), prior)
    cfg = json.loads(PARAM.read_text())
    output = []
    for r in archive:
        i = r["index"]
        old = base[i] if i is not None else missing()
        assert bool(old["244"]) == bool(r["244"])
        if r["244"]:
            assert all(
                abs(r["244"][k] - old["244"][k]) < 1e-5 for k in ("at", "t90", "onset")
            )
        new = apply(old, cfg)
        info = {
            "key": r["key"],
            "registered": i is not None,
            "geom": bool(i is not None and a["geom"][i]),
            "side334": old["side"],
            "side334R": new["side"],
            "route": new["route"],
        }
        info["310"] = previous[i]["310"] if i is not None else None
        for k in ("244", "316", "334"):
            info[k] = old[k]
        info[BASE] = new["334"]
        output.append(info)
    assert len(output) == 850
    verify()
    (B / "predicciones.json").write_text(json.dumps(output, allow_nan=False))
    print("Predicciones", len(output), flush=True)


def main():
    p = argparse.ArgumentParser(description="Base experimental de laboratorio 334R")
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--sellar", action="store_true")
    choice.add_argument("--banco", action="store_true")
    choice.add_argument("--video", type=Path)
    args = p.parse_args()
    if args.sellar:
        payload = guard()
        with SEAL.open("x") as f:
            f.write(json.dumps(payload, indent=2) + "\n")
    verify()
    if args.banco:
        matrix()
    if args.video:
        if not args.video.is_file():
            p.error("Video ausente")
        print("Investigación ·", BASE, "·", display(analyze(args.video)))


if __name__ == "__main__":
    main()
