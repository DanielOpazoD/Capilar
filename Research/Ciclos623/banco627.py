"""Reserva simulada de 627. Solo señales, referencia 612R y caché del lector 616.

Cargar entorno.sh. Sin argumentos se preparan las cuatro series. Si se procesan
por separado, generar luz627 antes de tono627. Estas dos series comparten familias.
El ajuste de tono actúa sobre las observaciones float32 de la cámara, por familia.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from adversario618 import adapt
from banco618 import baseline
from generar612 import simular

WORK = Path(__file__).resolve().parents[2] / "build/ciclos623"
BANKS = {
    "general627": (8200000, 1536, "general"),
    "luz627": (8203000, 2048, "otrasLuces"),
    "par627": (8206000, 384, "copias"),
}
PLAN = {**BANKS, "tono627": BANKS["luz627"]}


def labels(name, work=WORK):
    start, count, _ = PLAN[name]
    rows = json.loads((work / f"{name}.json").read_bytes())
    if len(rows) != count * 8 or any(
        row["id"] != f"{start + i // 8}.{i % 8}" or row["grupo"] != start + i // 8
        for i, row in enumerate(rows)
    ):
        raise ValueError("Familias incompletas o desordenadas")
    return rows


def check_blocks(name, work):
    _, count, _ = PLAN[name]
    expected = {f"raw{i:05}.npz" for i in range(0, count, 128)}
    if {p.name for p in (work / name).glob("raw*.npz")} != expected:
        raise ValueError("Bloques faltantes o ajenos al plan")


def transform(z, start, count):
    if z.shape != (8 * count, 121, 21, 3) or z.dtype != np.float32:
        raise ValueError("Bloque incompatible con las familias")
    out = np.empty_like(z)
    for i in range(count):
        sel = slice(i * 8, (i + 1) * 8)
        out[sel] = adapt(z[sel], start + i)
    np.testing.assert_array_equal(out[:, :21], z[:, :21])
    if not np.isfinite(out).all() or not np.any(out != z, axis=(1, 2, 3)).all():
        raise ValueError("Adaptación ausente o no finita")
    return out


def tone(work):
    start, count, _ = PLAN["tono627"]
    rows = labels("luz627", work)
    check_blocks("luz627", work)
    folder = work / "tono627"
    folder.mkdir(parents=True, exist_ok=True)
    for offset in range(0, count, 128):
        filename = f"raw{offset:05}.npz"
        with np.load(work / "luz627" / filename) as raw:
            z, q, pos = (raw[k] for k in ("z", "q", "pos"))
        if q.shape != (len(z), 121, 21) or pos.shape != (len(z), 121, 2):
            raise ValueError("Textura o pose incompatible con las observaciones")
        out = transform(z, start + offset, min(128, count - offset))
        np.savez(folder / filename, z=out, q=q, pos=pos)
    (work / "tono627.json").write_text(json.dumps(rows, allow_nan=False))


def generate(name, work=WORK, workers=2):
    start, count, kind = PLAN[name]
    if not (work / f"{name}.json").is_file():
        if name == "tono627":
            tone(work)
        else:
            simular(name, start, count, kind, work=work, workers=workers)
    check_blocks(name, work)
    rows = labels(name, work)
    if name == "tono627" and rows != labels("luz627", work):
        raise ValueError("Familias sin correspondencia")
    return rows


def cache616(name, work=WORK):
    import inferir616

    if name not in PLAN or name in inferir616.FIT + inferir616.CHECK:
        raise ValueError("La serie no corresponde a la reserva 627")
    previous = inferir616.WORK
    try:
        inferir616.WORK = work
        inferir616.infer(name)
    finally:
        inferir616.WORK = previous


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("series", nargs="*")
    cli.add_argument("--workers", type=int, default=2, choices=range(1, 6))
    args = cli.parse_args()
    import torch

    torch.set_num_threads(1)
    for name in args.series or PLAN:
        if name not in PLAN:
            cli.error(f"Serie desconocida {name}")
        rows = generate(name, workers=args.workers)
        baseline(name, rows, work=WORK, workers=args.workers)
        cache616(name)


if __name__ == "__main__":
    main()
