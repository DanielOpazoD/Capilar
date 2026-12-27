"""Rehacer los objetivos canónicos sin MP4, perfiles, relojes del lector ni predicciones."""

import argparse
import json
import sys
import time
from hashlib import sha256
from pathlib import Path


def deny_reader_files(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes)):
        return
    path = Path(
        args[0].decode(errors="replace") if isinstance(args[0], bytes) else args[0]
    )
    if (
        "raw" in path.parts
        or path.suffix.lower() in (".mp4", ".mov")
        or path.name
        in {
            "registros.json",
            "Lecturas.json",
            "perfiles.npz",
            "referencia.npz",
            "Resultados.json",
        }
    ):
        raise RuntimeError(
            "La reconstrucción canónica no debe consultar archivos del lector"
        )


if __name__ == "__main__":
    sys.addaudithook(deny_reader_files)

import numpy as np

from luz156 import (
    BANKS,
    GRID,
    OUT,
    atlas,
    diffuse,
    encode,
    interpolate,
    plan,
    scene,
    src,
)


def reconstruct(bank):
    _, arms = plan(bank)
    keys = []
    rgb = []
    rest = []
    d = []
    for arm, seeds in arms.items():
        for seed in seeds:
            states, batch = scene(bank, arm, seed)
            for j, ((r, h, _, _), rec) in enumerate(zip(states, batch, strict=True)):
                assert (seed, r["key"], j) == (rec["seed"], rec["key"], rec["index82"])
                if j == 0:
                    material = atlas(h, r)
                clock = np.arange(-round(30 * r["start"]), 301) / 30
                y, _, _, curve, _ = src.sim.fields(h, r, clock)
                keys.append(r["key"])
                rest.append(encode(material[0] * r["atten69"]))
                d.append(np.interp(GRID, clock, curve))
                rgb.append(encode(diffuse(material, r, interpolate(clock, y, GRID))))
    return dict(
        keys=np.asarray(keys),
        canonical=np.asarray(d, dtype="f"),
        rgbCanonical=np.stack(rgb),
        rest=np.stack(rest),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("banks", nargs="*")
    parser.add_argument("--wait", action="store_true")
    parser.add_argument(
        "--export",
        type=Path,
        help="Guardar exclusivamente los objetivos canónicos nuevos en otra carpeta",
    )
    opt = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    src.sim.pool_init()
    if opt.export:
        if opt.export.resolve() == OUT.resolve():
            raise ValueError(
                "Usar un directorio distinto al de las referencias originales"
            )
        opt.export.mkdir(exist_ok=True, parents=True)
    reports = {}
    for bank in opt.banks or BANKS:
        assert bank in BANKS
        file = OUT / f"{bank}.npz"
        while opt.wait and not file.exists():
            time.sleep(10)
        data = reconstruct(bank)
        if opt.export:
            with (opt.export / f"{bank}.npz").open("xb") as f:
                np.savez(f, **data)
        # La comparación solo ocurre después de reconstruir el banco completo.
        checked = False
        if file.exists():
            with np.load(file, allow_pickle=False) as truth:
                for key, a in data.items():
                    np.testing.assert_array_equal(a, truth[key])
            checked = True
        elif not opt.export:
            raise FileNotFoundError(file)
        reports[bank] = dict(
            videos=len(data["keys"]),
            compared=checked,
            sha256={k: sha256(v.tobytes()).hexdigest() for k, v in data.items()},
        )
        print(bank, reports[bank]["videos"], checked, flush=True, file=sys.stderr)
    print(json.dumps(reports, indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
