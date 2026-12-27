"""Auditoría cromática de 654, separada del lector y de la elección del T90.

Ver Optica659.md. El subcomando preparar solo regenera la verdad del simulador.
El subcomando evaluar consume cada etapa por separado tras cerrar su informe.
"""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np

import banco653

CASES = (
    "llega",
    "detenida",
    "sombra",
    "reflejo",
    "extendida",
    "giro",
    "mixta",
    "pendiente",
)
STAGES = {658: banco653.EXAM, 659: banco653.CONFIRM}
WORK = banco653.WORK
WINDOWS = {"0-10": slice(0, 101), "6-8": slice(60, 81), "8-10": slice(80, 101)}
METHODS = ("cruda", "recentrada", "control", "regional")
METRICS = ("maeSitio", "maeMedia", "maeEspacial")


def _digest(z):
    return sha256(np.ascontiguousarray(z, dtype=np.float32)).hexdigest()


def generator(seed):
    """Mismas dos extracciones que datos602.family para origen general."""
    rng = np.random.default_rng([602, seed])
    return ("596" if rng.random() < 0.56 else "590"), bool(rng.random() < 0.33)


def truth(seed):
    from objetivo608 import family

    key, shift = generator(seed)
    original, target = family(key, seed, shift)
    if tuple(item[0] for item in original) != CASES:
        raise ValueError("Orden de escenas incompatible")
    if (
        target.shape != (8, 101, 13, 3)
        or not np.isfinite(target).all()
        or np.any(target[2:6])
    ):
        raise ValueError("Referencia tisular incompatible")
    # La huella solo audita la alineación de la exposición base tras el cierre.
    return target, _digest(np.stack([item[3] for item in original]))


def seeds(start, count):
    from banco630 import origin

    return [s for s in range(start, start + count) if origin(start, s) == "general"]


def _cache(root, split):
    return Path(root) / "optica" / f"{split}_objetivo.npz"


def prepare(stages, workers=3, work=WORK):
    """Generar a partir del plan. No lee observaciones, predicciones ni resultados."""
    if workers < 1:
        raise ValueError("Se necesita al menos un proceso")
    with ProcessPoolExecutor(workers) as pool:
        for stage in stages:
            for split, plan in STAGES[stage].items():
                ids = seeds(*plan)
                ideal = np.empty((len(ids), 8, 101, 13, 3), np.float32)
                digest = []
                for i, (target, code) in enumerate(pool.map(truth, ids, chunksize=8)):
                    ideal[i] = target
                    digest.append(code)
                path = _cache(work, split)
                path.parent.mkdir(parents=True, exist_ok=True)
                tmp = path.with_suffix(".tmp.npz")
                np.savez(
                    tmp, seeds=np.array(ids), target=ideal, digest=np.asarray(digest)
                )
                tmp.replace(path)
                print(split, len(ids), "familias de referencia", flush=True)


def _reference(path, ids):
    with np.load(path, allow_pickle=False) as f:
        target, code = f["target"], f["digest"]
        if not np.array_equal(f["seeds"], ids):
            raise ValueError("Cambiaron las familias de la referencia")
    if (
        target.shape != (len(ids), 8, 101, 13, 3)
        or target.dtype != np.float32
        or not np.isfinite(target).all()
        or np.any(target[:, 2:6])
        or code.shape != (len(ids),)
    ):
        raise ValueError("Objetivos espaciales incompletos")
    return target, code


def errors(prediction, target):
    """Vector por toma, ventana y medida. Se conserva el signo hasta promediar."""
    if (
        prediction.shape != target.shape
        or target.shape[1:] != (101, 13, 3)
        or not np.isfinite(prediction).all()
        or not np.isfinite(target).all()
    ):
        raise ValueError("Campos ópticos incompatibles")
    residual = np.subtract(prediction, target, dtype=np.float64)
    common = residual.mean(2, keepdims=True)
    per_site = np.abs(residual).mean(3)
    mean_mae = np.abs(common).mean((2, 3))
    spatial = np.abs(residual - common).mean((2, 3))
    series = []
    for window in WINDOWS.values():
        sites = per_site[:, window].mean(1)
        series.append(
            np.column_stack(
                (
                    sites.mean(1),
                    mean_mae[:, window].mean(1),
                    spatial[:, window].mean(1),
                    sites,
                )
            )
        )
    return np.stack(series, axis=1)


def _batch(args, target, maps, device):
    z, q, pos = args
    control, regional = maps(z, q, pos, device=device)
    raw = z[:, 20:, :13]
    centered = raw - z[:, :20, :13].mean(1, keepdims=True)
    return np.stack(
        [errors(p, target) for p in (raw, centered, control, regional)], axis=1
    )


def measure(bank, ids, reference, labels, blocks, maps, device="cpu", batch=192):
    """Una cámara por paso. Solo z, q y pos entran en la red."""
    if batch < 1:
        raise ValueError("Se requiere un tamaño de lote positivo")
    target, code = reference
    selected = np.asarray([r["origen"] == "general" for r in labels])
    expected = [(seed, k) for seed in ids for k in CASES]
    identity = [(r["grupo"], r["caso"]) for r in labels if r["origen"] == "general"]
    if identity != expected:
        raise ValueError("Las etiquetas no corresponden a la verdad simulada")
    output = []
    offset = taken = 0
    for z, q, pos in blocks:
        n = len(z)
        if n % 8 or not n or n != len(q) or n != len(pos) or offset + n > len(labels):
            raise ValueError("Bloque incompleto")
        mask = selected[offset : offset + n]
        offset += n
        if not mask.any():
            continue
        if np.any(mask.reshape(-1, 8) != mask[::8, None]):
            raise ValueError("Una familia pertenece a varios orígenes")
        args = tuple(x[mask] for x in (z, q, pos))
        size = len(args[0])
        if bank.endswith("base"):
            for k in range(0, size, 8):
                if code[(taken + k) // 8] != _digest(args[0][k : k + 8]):
                    raise ValueError("La referencia no reproduce la observación base")
        expected_map = target[taken // 8 : (taken + size) // 8].reshape(
            size, 101, 13, 3
        )
        for i in range(0, size, batch):
            s = slice(i, i + batch)
            output.append(
                _batch(tuple(x[s] for x in args), expected_map[s], maps, device)
            )
        taken += size
    if offset != len(labels) or taken != 8 * len(ids):
        raise ValueError("Se perdieron observaciones del grupo general")
    joined = np.concatenate(output)
    return joined.reshape(len(ids), 8, *joined.shape[1:])


def summarize(stage, camera, scores):
    """Medias y diferencias de errores. En el total se agrupan las ocho variantes."""
    names = (*METRICS, *(f"maeZona{i:02}" for i in range(1, 14)))
    if scores.shape[1:] != (8, len(METHODS), len(WINDOWS), len(names)):
        raise ValueError("Faltan resultados por zona")
    n = len(scores)
    if n < 2:
        raise ValueError("Se necesitan varias familias")
    for case, label in enumerate((*CASES, "todas")):
        values = scores[:, case] if case < len(CASES) else scores.mean(1)
        avg = values.mean(0)
        for window, segment in enumerate(WINDOWS):
            for m, method in enumerate(METHODS):
                row = {
                    "etapa": stage,
                    "camara": camera,
                    "origen": "general",
                    "caso": label,
                    "ventanaS": segment,
                    "metodo": method,
                    "familias": n,
                    "tomas": n if label != "todas" else n * 8,
                }
                row.update(zip(names, avg[m, window], strict=True))
                for ref in ("cruda", "control"):
                    index = METHODS.index(ref)
                    diff = values[:, m, window, :3] - values[:, index, window, :3]
                    means = diff.mean(0)
                    radii = 1.959963984540054 * diff.std(0, ddof=1) / np.sqrt(n)
                    for k, value, radius in zip(METRICS, means, radii, strict=True):
                        key = "delta" + k[3:] + ref.capitalize()
                        row[key] = value
                        row[key + "Inf95"] = value - radius
                        row[key + "Sup95"] = value + radius
                yield row


def evaluate(stage, device="cpu", batch=192):
    """Ejecutar bajo petición una vez cerrada la etapa, sin cambiar su decisión."""
    from inferir654 import maps

    full = []
    sources = {}
    for split, plan in STAGES[stage].items():
        ids = seeds(*plan)
        sources[split] = ids, _reference(_cache(WORK, split), ids)
    for camera in banco653.CAMERAS:
        collected = []
        for split, (ids, reference) in sources.items():
            bank = split + camera
            scores = measure(
                bank,
                ids,
                reference,
                banco653.rows(bank),
                banco653.blocks(bank, size=1024),
                maps,
                device=device,
                batch=batch,
            )
            collected.append(scores)
            print(bank, len(scores), "familias", flush=True)
        full.extend(summarize(stage, camera, np.concatenate(collected)))
    path = WORK / f"Optica{stage}.csv"
    tmp = path.with_suffix(".tmp.csv")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, fieldnames=list(full[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(full)
    tmp.replace(path)
    return path


if __name__ == "__main__":
    import os

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("fase", choices=("preparar", "evaluar"))
    cli.add_argument("etapas", type=int, choices=STAGES, nargs="+")
    cli.add_argument("--workers", type=int, default=3)
    cli.add_argument("--device", default=os.getenv("CAPILAR_654", "cpu"))
    cli.add_argument("--batch", type=int, default=192)
    args = cli.parse_args()
    if len(set(args.etapas)) != len(args.etapas):
        cli.error("No repetir una etapa")
    if args.fase == "preparar":
        prepare(args.etapas, args.workers)
    else:
        import torch

        torch.set_num_threads(1)
        for stage in args.etapas:
            print(evaluate(stage, args.device, args.batch))
