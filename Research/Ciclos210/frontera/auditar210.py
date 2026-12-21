"""Comprobar la física y el mismo máster RGB en las tres codificaciones."""

import argparse
from pathlib import Path

import numpy as np

from frontera210 import GROUPS, ROOT, SEEDS, base, init
from verificar210 import verify

HERE = Path(__file__).resolve().parent
read = base.core.read
write = base.core.atomic


def movie(group, record):
    return ROOT / group / "reto/clips" / (record["key"] + ".mp4")


def audit_video():
    init()
    # Importar después de init para que el auditor compartido lea las rutas de este banco.
    import auditar as original

    assert original.ROOT == ROOT / "frontera"
    sources = {g: read(ROOT / g / "Manifiesto.json") for g in GROUPS}
    assert all(len(rows) == 256 for rows in sources.values())
    scenes = []
    for i, seed in enumerate(SEEDS):
        native = sources["frontera"][4 * i : 4 * i + 4]
        scene = original.check(seed, native)
        first = scene.pop("first")
        shape = next(base.series("reto", seed))[1].rest.shape
        for clip, r in zip(scene["clips"], native, strict=True):
            rgb = (base.ROOT / "rgb" / (r["key"] + ".sha256")).read_text().strip()
            assert rgb == f"SHA256={r['rgbSHA']}"
            clip.pop("sha")
            clip.update(rgb=r["rgbSHA"])
        scene["copies"] = {}
        for g, crf in GROUPS.items():
            subset = sources[g][4 * i : 4 * i + 4]
            files = [movie(g, r) for r in subset]
            for r, entry, path in zip(native, subset, files, strict=True):
                assert entry == dict(r, sha=base.core.digest(path), crf=crf or r["crf"])
            scene["copies"][g] = {
                "crf": subset[0]["crf"],
                "sha": [r["sha"] for r in subset],
                "first": first
                if g == "frontera"
                else original.decode(files, shape, scene["k0"] + 301),
            }
        scenes.append(scene)
        if i % 8 == 7:
            print("manos", i + 1, flush=True)
    proof = verify(scenes)
    write(HERE / "Escenas.json", scenes)
    write(HERE / "Integridad.json", proof)
    print(proof)


def audit_registration(group):
    rows = read(ROOT / group / "Manifiesto.json")
    scenes = read(HERE / "Escenas.json")
    assert len(rows) == 4 * len(scenes) == 256
    reasons = []
    for i, r in enumerate(rows):
        s = scenes[i // 4]
        assert (
            s["clips"][i % 4]["key"] == r["key"]
            and s["copies"][group]["sha"][i % 4] == r["sha"]
        )
        with np.load(ROOT / group / "registro" / (r["key"] + ".npz")) as z:
            assert z["digest"].item() == r["sha"]
            reason = z["reason"].item()
            if reason == "ok":
                assert z["raw"].shape == (39, 150, 4) and z["x"].shape == (38, 244)
                assert all(np.isfinite(z[f]).all() for f in ("raw", "onset", "x"))
                assert {"g", "h"}.issubset(z.files)
            else:
                assert reason in ("geometría", "sin seguimiento")
            reasons.append(reason)
    write(HERE / f"Registro-{group}.json", reasons)
    print(group, len(reasons), reasons.count("ok"))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("grupo", choices=["pixeles", *GROUPS])
    args = p.parse_args()
    if args.grupo == "pixeles":
        audit_video()
    else:
        audit_registration(args.grupo)
