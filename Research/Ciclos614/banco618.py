"""Réplicas independientes del lector 612R con familias y perfiles inéditos.

Desde Ciclos614, cargar el entorno y ejecutar banco618.py con los nombres
de las series. Swift puede ejecutarse en paralelo en otro proceso.
"""

import argparse
import json
import os
from pathlib import Path

import numpy as np
from generar612 import preparar, simular, swift

WORK = Path(__file__).resolve().parents[2] / "build/ciclos614"
BANKS = {
    "central618": (6600000, 1536, "general"),
    "luz618": (6603000, 1536, "otrasLuces"),
    "par618": (6606000, 384, "copias"),
    "swift618": (68000, 128, "swift"),
}


def generate(name, work=WORK, workers=3):
    start, count, kind = BANKS[name]
    root = Path(work)
    root.mkdir(parents=True, exist_ok=True)
    label = root / f"{name}.json"
    if not label.is_file():
        if kind == "swift":
            swift(name, start, count, work=root)
        else:
            simular(name, start, count, kind, work=root, workers=workers)
    rows = json.loads(label.read_bytes())
    if {r["grupo"] for r in rows} != set(range(start, start + count)):
        raise ValueError("Conjunto de familias incompatible")
    if len(rows) != (12 * count + count // 4 if kind == "swift" else 8 * count):
        raise ValueError("Serie incompleta")
    return rows


def indicators(name, work=WORK):
    from reconstruir610 import restore

    root = Path(work)
    path = root / f"{name}_indicadores.npz"
    if not path.is_file():
        batches = []
        for raw in sorted((root / name).glob("raw*.npz")):
            with np.load(raw) as data:
                z, q, p = (data[k] for k in ("z", "q", "pos"))
            for i in range(0, len(z), 192):
                sel = slice(i, i + 192)
                f, _ = restore(
                    z[sel], q[sel], p[sel], device=os.environ.get("CAPILAR_610", "cpu")
                )
                batches.append(f)
        if not batches:
            raise ValueError("Faltan bloques de observaciones")
        np.savez(
            path, **{k: np.concatenate([a[k] for a in batches]) for k in batches[0]}
        )
    with np.load(path) as f:
        return dict(f)


def baseline(name, rows, work=WORK, workers=3):
    from decision611 import decide
    from evaluar612 import verify

    root = Path(work)
    prior = root / f"{name}_607.npz"
    if not prior.is_file():
        preparar(name, work=root, workers=workers)
    f = indicators(name, work=root)
    if any(v.shape != (len(rows),) or not np.isfinite(v).all() for v in f.values()):
        raise ValueError("Indicadores incompatibles")
    with np.load(prior) as a:
        d = decide(a["t"], a["score"], a["valid"], f, "612R")
        if np.isfinite(d[~a["valid"]]).any():
            raise ValueError("Se emitió una cifra sin soporte")
    verify(rows, d)
    path = root / f"{name}_612R.npy"
    if path.exists():
        np.testing.assert_allclose(np.load(path), d, atol=1e-6, rtol=0, equal_nan=True)
    else:
        np.save(path, d)
    print(name, "612R listo", len(d), flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "series", nargs="*", help="Por omisión se procesan las cuatro series"
    )
    cli.add_argument("--workers", type=int, default=3)
    args = cli.parse_args()
    for key in args.series or BANKS:
        if key not in BANKS:
            cli.error(f"Serie desconocida {key}")
        rows = generate(key, work=WORK, workers=args.workers)
        baseline(key, rows, work=WORK, workers=args.workers)


if __name__ == "__main__":
    main()
