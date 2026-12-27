"""Recuperar observaciones de desarrollo y generar cuatro réplicas con 657P.

Con entorno.sh cargado, ejecutar "$P" -Bu banco660.py e658 f658 g659 h659
para recuperar observaciones. Para los bancos nuevos usar
"$P" -Bu banco660.py e664 f664 g665 h665 --workers 9. No se calculan métricas.
Para MPS, exportar CAPILAR_610, CAPILAR_616, CAPILAR_624, CAPILAR_631,
CAPILAR_638, CAPILAR_645 y CAPILAR_654 con valor mps. Las entradas nuevas, las características
y la referencia _657P.npy están en build/ciclos660. Solo las etiquetas y
características de desarrollo se leen de build/ciclos653.
"""

import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import banco630 as raw
import banco653 as prior
import numpy as np

WORK = Path(__file__).resolve().parents[2] / "build/ciclos660"
CAMERAS = prior.CAMERAS
DEV = {**prior.EXAM, **prior.CONFIRM}
EXAM = {"e664": (13_650_000, 2048), "f664": (13_750_000, 2048)}
CONFIRM = {"g665": (13_850_000, 2048), "h665": (13_950_000, 2048)}
SPLITS = {**DEV, **EXAM, **CONFIRM}
PLAN = {
    key + c: (n, count, "mixto") for key, (n, count) in SPLITS.items() for c in CAMERAS
}


def register():
    from confirmar635 import COUNT, FIRST, SPLIT

    prior.register()
    known = {
        **raw.SPLITS,
        SPLIT: (FIRST, COUNT),
        "entrenamiento654": (12_000_000, 50_000),
        "entrenamiento661": (13_100_000, 100_000),
    }
    for split, (start, n) in SPLITS.items():
        for name, (seed, m) in known.items():
            if name == split:
                if (start, n) != (seed, m):
                    raise ValueError("Partición ya utilizada")
            elif max(start, seed) < min(start + n, seed + m):
                raise ValueError(f"Solapamiento entre {name} y {split}")
        known[split] = start, n
    raw.SPLITS.update(SPLITS)
    raw.PLAN.update(PLAN)


def _source(bank):
    if bank not in PLAN:
        raise ValueError("Serie desconocida")
    return prior.WORK if bank[:4] in DEV else WORK


def rows(bank):
    data = json.loads((_source(bank) / f"{bank}.json").read_bytes())
    start, n, _ = PLAN[bank]
    if len(data) != n * 8 or any(
        r["grupo"] != start + j // 8 or r["id"] != f"{start + j // 8}.{j % 8}"
        for j, r in enumerate(data)
    ):
        raise ValueError("Etiquetas incompletas o cambiadas de orden")
    return data


def blocks(bank, size=192):
    """Genera solo las observaciones z, q y pos, sin etiquetas."""
    _source(bank)
    register()
    yield from raw.blocks(bank, size=size, work=WORK)


def cached(bank):
    """Conserva el orden a, f, g, h, k, s, u, r y excluye las cabezas de ablación."""
    root = _source(bank)

    def load(key):
        with np.load(root / f"{bank}_{key}.npz", allow_pickle=False) as h:
            return {
                k: h[k]
                for k in h
                if key not in ("645", "654") or not k.startswith(("control", "paired"))
            }

    a, f, g, h, k, u = map(load, ("ref625", "625", "631", "638", "645", "654"))
    s = np.load(root / f"{bank}_spatial.npy", allow_pickle=False)
    expected = PLAN[bank][1] * 8
    for part in (a, f, g, h, k, u):
        if not part or any(v.ndim == 0 or len(v) != expected for v in part.values()):
            raise ValueError("Características temporales incompletas")
    if s.shape != (expected, 49) or not np.isfinite(s).all():
        raise ValueError("Características espaciales incompatibles")
    columns = []
    for key, width in (("fisica", 58), ("perfil", 36)):
        col = np.load(root / f"{bank}_{key}.npy", allow_pickle=False)
        if col.shape != (expected, width) or not np.isfinite(col).all():
            raise ValueError(f"Dimensiones o datos de {key} incompatibles")
        columns.append(col)
    return a, f, g, h, k, s, u, np.column_stack(columns)


def restore(split, workers=5):
    if split not in DEV:
        raise ValueError("Se esperaba una serie de desarrollo")
    register()
    WORK.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=WORK) as tmp:
        folder = Path(tmp)
        raw.generate(split, work=folder, workers=workers)
        raw.verify(split, work=folder)
        for suffix in (*CAMERAS, "_camara"):
            name = f"{split}{suffix}.json"
            if (folder / name).read_bytes() != (prior.WORK / name).read_bytes():
                raise ValueError("Cambió el banco histórico " + name)
        for c in CAMERAS:
            dest = WORK / (split + c)
            dest.mkdir(exist_ok=True)
            for path in (folder / (split + c)).glob("raw*.npz"):
                path.replace(dest / path.name)
    print(split, "raw disponibles", flush=True)


def reference(bank):
    """Preparación de la referencia congelada sin calcular aciertos ni errores."""
    if _source(bank) != WORK:
        raise ValueError("Desarrollo conserva las referencias históricas")
    import decision657
    import fisica655
    import inferir631
    import inferir638
    import inferir645
    import inferir654
    import perfil656
    from banco644 import _threads
    from evaluar612 import verify
    from huella647 import spatial

    register()
    _threads()
    raw.reference(bank, work=WORK)
    networks = {
        "631": inferir631,
        "638": inferir638,
        "645": inferir645,
        "654": inferir654,
    }
    entries = {key: [] for key in networks}
    features = {"spatial": [], "fisica": [], "perfil": []}
    for args in blocks(bank):
        for key, net in networks.items():
            device = os.getenv("CAPILAR_" + key, "cpu")
            entries[key].append(net.predict(*args, device=device, compare=True)[0])
        features["spatial"].append(spatial(args[0]))
        features["fisica"].append(fisica655.extract(*args))
        features["perfil"].append(perfil656.profile(args[0]))
    for key, parts in entries.items():
        merged = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
        target = WORK / f"{bank}_{key}.npz"
        tmp = target.with_suffix(".tmp.npz")
        np.savez(tmp, **merged)
        tmp.replace(target)
    for key, values in features.items():
        target = WORK / f"{bank}_{key}.npy"
        tmp = target.with_suffix(".tmp.npy")
        np.save(tmp, np.vstack(values))
        tmp.replace(target)
    decisions = decision657.candidates(*cached(bank))
    labels = rows(bank)
    for key in ("648S", "657P"):
        verify(labels, decisions[key])
        target = WORK / f"{bank}_{key}.npy"
        tmp = target.with_suffix(".tmp.npy")
        np.save(tmp, decisions[key])
        tmp.replace(target)
    print(bank, "referencia 657P disponible", flush=True)


def prepare(splits, stage="todo", workers=9):
    if not splits or len(set(splits)) != len(splits) or set(splits) - SPLITS.keys():
        raise ValueError("Particiones inválidas o duplicadas")
    if stage not in ("todo", "datos", "check", "cache") or workers < 1:
        raise ValueError("Fase o número de procesos inválido")
    register()
    fresh = []
    for split in splits:
        if split in DEV:
            if stage not in ("todo", "datos"):
                raise ValueError("No se recalculan referencias históricas")
            restore(split, workers)
        else:
            if stage in ("todo", "datos"):
                raw.generate(split, work=WORK, workers=workers)
            raw.verify(split, work=WORK)
            fresh.extend(split + c for c in CAMERAS)
    if fresh and stage in ("todo", "cache"):
        with ProcessPoolExecutor(min(workers, len(fresh))) as pool:
            list(pool.map(reference, fresh))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("partitions", choices=list(SPLITS), nargs="+")
    cli.add_argument(
        "--fase", choices=("todo", "datos", "check", "cache"), default="todo"
    )
    cli.add_argument("--workers", type=int, default=9)
    args = cli.parse_args()
    prepare(args.partitions, args.fase, args.workers)
