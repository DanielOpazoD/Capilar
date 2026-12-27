"""Confirmación independiente con el doble de familias de dos luces.

Ejecutar banco621.py tras cargar entorno.sh. Si se solicitan las series por
separado, generar luz621 antes que tono621. El cambio de tono opera sobre el
RGB logarítmico ya almacenado en float32, con un único adaptador por familia.
Las tomas emparejadas no añaden familias independientes.
"""

import argparse
import json

import numpy as np

from adversario618 import adapt
from banco619 import WORK, baseline, simular

PLAN = {
    "control621": (7300000, 768, "general"),
    "luz621": (7303000, 1536, "otrasLuces"),
}
PLAN["tono621"] = PLAN["luz621"]


def labels(name, work):
    start, count, _ = PLAN[name]
    rows = json.loads((work / f"{name}.json").read_bytes())
    if len(rows) != count * 8 or any(
        row["id"] != f"{start + i // 8}.{i % 8}" or row["grupo"] != start + i // 8
        for i, row in enumerate(rows)
    ):
        raise ValueError("Familias incompletas o desordenadas")
    return rows


def tone(work):
    start, count, _ = PLAN["tono621"]
    folder = work / "tono621"
    folder.mkdir(parents=True, exist_ok=True)
    rows = labels("luz621", work)
    for offset in range(0, count, 128):
        filename = f"raw{offset:05}.npz"
        with np.load(work / "luz621" / filename) as raw:
            z, q, pos = (raw[k] for k in ("z", "q", "pos"))
        n = min(128, count - offset)
        if z.shape != (8 * n, 121, 21, 3) or len(q) != len(z) or len(pos) != len(z):
            raise ValueError("Bloque incompatible con las familias")
        out = np.empty_like(z)
        for i in range(n):
            sel = slice(i * 8, (i + 1) * 8)
            out[sel] = adapt(z[sel], start + offset + i)
            if np.array_equal(out[sel], z[sel]):
                raise ValueError("Familia sin adaptación de color")
        np.testing.assert_array_equal(out[:, :21], z[:, :21])
        np.savez(folder / filename, z=out, q=q, pos=pos)
    (work / "tono621.json").write_text(json.dumps(rows, allow_nan=False))


def generate(name, work=WORK, workers=3):
    start, count, kind = PLAN[name]
    if not (work / f"{name}.json").is_file():
        if name == "tono621":
            tone(work)
        else:
            simular(name, start, count, kind, work=work, workers=workers)
    rows = labels(name, work)
    if name == "tono621" and rows != labels("luz621", work):
        raise ValueError("Familias sin correspondencia")
    return rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("series", nargs="*")
    cli.add_argument("--workers", type=int, default=3)
    args = cli.parse_args()
    for name in args.series or PLAN:
        if name not in PLAN:
            cli.error(f"Serie desconocida {name}")
        rows = generate(name, workers=args.workers)
        baseline(name, rows, work=WORK, workers=args.workers)
        from inferir616 import infer

        infer(name)


if __name__ == "__main__":
    main()
