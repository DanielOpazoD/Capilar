"""Bancos Directa 570 con tres exposiciones pareadas y una referencia congelada.

Desde Ciclos630 y con el entorno cargado, ejecutar banco630.py d630 para
desarrollo. Las réplicas e630 y f630 se guardan sin evaluar resultados.
"""

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

WORK = Path(__file__).resolve().parents[2] / "build/ciclos630"
SPLITS = {"d630": (8600000, 1024), "e630": (8700000, 1536), "f630": (8800000, 1536)}
CAMERAS = ("base", "tono", "deriva")
PLAN = {
    split + camera: (start, count, "mixto")
    for split, (start, count) in SPLITS.items()
    for camera in CAMERAS
}
FIELDS = {"z": (121, 21, 3), "q": (121, 21), "pos": (121, 2)}


def origin(start, seed):
    # Cada bloque de 64 familias abarca ocho repeticiones de cada intervalo.
    block, index = divmod(int(seed) - int(start), 64)
    rng = np.random.default_rng([630, start, block, index % 8])
    k = rng.permutation(8)[index // 8]
    return "general" if k < 3 else "otrasLuces" if k < 7 else "copias"


def _ramp(x):
    x = np.clip(x, 0, 1)
    return x**2 * (3 - 2 * x)


def field(seed):
    """Intervención de luz posterior a la captura, sin consultar los datos."""
    from dominio596 import XY

    rng = np.random.default_rng([630, 55, int(seed)])
    u = rng.uniform
    t = np.arange(101)[:, None] / 10
    # Fuente dominante de temperatura variable, o mezcla de otras bandas.
    warm = bool(rng.integers(2))
    angle = u(-1.20, -0.57) if warm else u(0, np.pi)
    direction = np.array([np.cos(angle), np.sin(angle), u(-0.35, 0.35)])
    if rng.integers(2):
        direction *= -1
    scale = u(0.10, 0.88)
    form = rng.choice(["centro", "periferia", "lateral", "uniforme"])
    point = XY - u(-0.22, 0.22, size=2)
    radius = np.sum((point / u(0.32, 0.78, size=2)) ** 2, axis=1)
    peak = np.exp(-0.5 * radius)
    axis = u(-np.pi, np.pi)
    along = point @ np.array([np.cos(axis), np.sin(axis)])
    intensity = {
        "centro": peak,
        "periferia": 1 - peak,
        "lateral": 1 / (1 + np.exp(along / u(0.09, 0.38))),
        "uniforme": np.ones(21),
    }[form]
    floor = u(0.05, 0.50)
    shape = floor + (1 - floor) * intensity
    # Desplazamiento del frente de luz. La referencia basal y t=0 no cambian.
    delay = np.clip(u(0.14, 1.7) + along * u(-0.95, 0.95), 0.05, 2.5)
    pulse = _ramp((t - delay) / u(1.1, 5.5))
    transient = bool(rng.integers(2))
    if transient:
        pulse *= 1 - _ramp((t - u(5.6, 7.9)) / u(1.3, 3.1))
    gain = (scale * shape * pulse)[..., None] * direction
    return gain, {
        "espectro": "termico" if warm else "libre",
        "perfil": str(form),
        "transitoria": transient,
        "escala": float(scale),
        "direccion": direction.tolist(),
    }


def derive(z, seed):
    if z.shape != (8, 121, 21, 3) or z.dtype != np.float32:
        raise ValueError("Se necesita una familia completa en float32")
    change, desc = field(seed)
    other = z.copy()
    other[:, 20:] += change
    return other, desc


def _simulate(job):
    from adversario618 import adapt
    from datos602 import generate

    start, seed = job
    source = origin(start, seed)
    rows, data = generate((source, seed))
    z = data["z"]
    drift, meta = derive(z, seed)
    tone = adapt(z, seed).astype("f")
    for row in rows:
        row["origen"] = source
    return rows, meta, data, tone, drift


def generate(split, work=WORK, workers=4):
    start, count = SPLITS[split]
    work = Path(work)
    for k in CAMERAS:
        (work / (split + k)).mkdir(exist_ok=True, parents=True)
    rows, params = [], []
    with ProcessPoolExecutor(workers) as pool:
        for i in range(0, count, 128):
            jobs = [(start, s) for s in range(start + i, start + min(i + 128, count))]
            block = list(pool.map(_simulate, jobs, chunksize=4))
            rows.extend(row for batch in block for row in batch[0])
            params.extend(
                dict(grupo=s, **item[1])
                for (_, s), item in zip(jobs, block, strict=True)
            )
            base = {k: np.concatenate([batch[2][k] for batch in block]) for k in FIELDS}
            for j, camera in enumerate(CAMERAS):
                z = (
                    base["z"]
                    if j == 0
                    else np.concatenate([batch[2 + j] for batch in block])
                )
                np.savez(
                    work / (split + camera) / f"raw{i:05}.npz",
                    z=z,
                    q=base["q"],
                    pos=base["pos"],
                )
            print(split, i + len(jobs), "familias", flush=True)
    for k in CAMERAS:
        (work / (split + k + ".json")).write_text(json.dumps(rows, allow_nan=False))
    (work / (split + "_camara.json")).write_text(json.dumps(params, allow_nan=False))


def _paths(bank, work):
    _, count, _ = PLAN[bank]
    paths = [work / bank / f"raw{i:05}.npz" for i in range(0, count, 128)]
    if sorted((work / bank).glob("raw*.npz")) != paths:
        raise ValueError(f"Bloques distintos del plan de {bank}")
    return paths


def _data(path, n):
    with np.load(path, allow_pickle=False) as handle:
        if set(handle.files) != set(FIELDS):
            raise ValueError("La entrada debe contener solo color, textura y posición")
        data = tuple(handle[k] for k in FIELDS)
    for key, x in zip(FIELDS, data, strict=True):
        if x.shape != (n,) + FIELDS[key] or x.dtype != np.float32:
            raise ValueError(f"Dimensiones incompatibles en {path}")
        valid = np.isfinite(x).reshape(n, -1).all(1)
        if key == "pos":
            # En la captura pasiva el giroscopio puede no estar disponible.
            valid |= np.isnan(x).reshape(n, -1).all(1)
        if not valid.all():
            raise ValueError(f"Señal inválida en {path}")
    return data


def blocks(bank, size=192, work=WORK):
    """Entrega por lotes z, q y pos de una sola condición. Nunca abre etiquetas."""
    if size < 1:
        raise ValueError("El tamaño de lote debe ser positivo")
    _, count, _ = PLAN[bank]
    for j, path in enumerate(_paths(bank, Path(work))):
        n = 8 * min(128, count - j * 128)
        data = _data(path, n)
        for i in range(0, n, size):
            yield tuple(x[i : i + size] for x in data)


def verify(split, work=WORK):
    """Audita referencias, emparejamiento, igualdad de las copias y transformación."""
    from banco627 import transform

    work = Path(work)
    start, count = SPLITS[split]
    labels = [(work / (split + k + ".json")).read_bytes() for k in CAMERAS]
    rows = json.loads(labels[0])
    params = json.loads((work / (split + "_camara.json")).read_bytes())
    if len(set(labels)) != 1 or len(rows) != 8 * count or len(params) != count:
        raise ValueError("Falta el emparejamiento de las tres exposiciones")
    paths = [_paths(split + k, work) for k in CAMERAS]
    for j, (a, b, c) in enumerate(zip(*paths, strict=True)):
        m = min(count - 128 * j, 128)
        base, tone, drift = [_data(p, 8 * m) for p in (a, b, c)]
        for other in (tone, drift):
            for k in (1, 2):
                np.testing.assert_array_equal(base[k], other[k])
            np.testing.assert_array_equal(base[0][:, :21], other[0][:, :21])
        np.testing.assert_array_equal(tone[0], transform(base[0], start + j * 128, m))
        for i in range(m):
            index = j * 128 + i
            seed = start + index
            sl = slice(8 * i, 8 * i + 8)
            source = origin(start, seed)
            trials = rows[8 * index : 8 * index + 8]
            cases = [
                "llega",
                "detenida",
                "sombra",
                "copia" if source == "copias" else "reflejo",
                "extendida",
                "giro",
                "mixta",
                "pendiente",
            ]
            if [r["caso"] for r in trials] != cases:
                raise ValueError("Casos fuera de orden o control incompatible")
            for k, row in enumerate(trials):
                expected = (f"{seed}.{k}", seed, source)
                if (row["id"], row["grupo"], row["origen"]) != expected:
                    raise ValueError("Familia fuera del plan")
                time = row["verdad"]
                if (time is not None) != (k == 0) or (k == 0 and not 0 < time <= 8):
                    raise ValueError("Referencia incompatible con la ventana")
                if row["tardio"] is not None and not (
                    k == 7 and 8 < row["tardio"] <= 10
                ):
                    raise ValueError("Fecha tardía fuera del seguimiento")
            if source == "copias":
                for version in (base, tone, drift):
                    for x in version:
                        np.testing.assert_array_equal(x[sl][0], x[sl][3])
            z2, meta = derive(base[0][sl], seed)
            if dict(grupo=seed, **meta) != params[index]:
                raise ValueError("Configuración de luz incorrecta")
            np.testing.assert_array_equal(z2, drift[0][sl])
    print(split, "entradas comprobadas", flush=True)
    return rows


def reference(bank, work=WORK):
    """Reproduce 629 sin evaluar la precisión ni seleccionar otros modelos."""
    import inferir616
    import inferir625
    import torch
    from banco618 import baseline
    from decision628 import read
    from evaluar612 import verify as check
    from referencia625 import reference as fuse

    torch.set_num_threads(1)
    rows = json.loads((work / (bank + ".json")).read_bytes())
    baseline(bank, rows, work=work, workers=2)

    def join(items):
        return {k: np.concatenate([d[k] for d in items]) for k in items[0]}

    parts, currents = [], []
    for args in blocks(bank, work=work):
        n = inferir616.predict(
            *args, device=os.getenv("CAPILAR_616", "cpu"), camera=True
        )
        f, _ = inferir625.predict(
            *args, device=os.getenv("CAPILAR_624", "cpu"), ablation=True
        )
        parts.append(n)
        currents.append(f)
    spatial, data = join(parts), join(currents)
    with np.load(work / f"{bank}_607.npz") as h:
        t, s, v = [h[k] for k in ("t", "score", "valid")]
    with np.load(work / f"{bank}_indicadores.npz") as h:
        aux = dict(h)
    ref = fuse(t, s, v, aux, spatial)
    result = read(ref, data, "629")
    check(rows, result)
    if np.any(np.isfinite(result) & (~v | ~data["ok"])):
        raise ValueError("Cifra sin apoyo de las señales")
    np.savez(work / f"{bank}_616.npz", **spatial)
    np.savez(work / f"{bank}_ref625.npz", **ref)
    np.savez(work / f"{bank}_625.npz", **data)
    np.save(work / f"{bank}_621.npy", ref["b"])
    np.save(work / f"{bank}_629.npy", result)
    print(bank, "referencia disponible", flush=True)


def _one(bank):
    with (WORK / (bank + ".log")).open("w") as log:
        subprocess.run(
            [sys.executable, "-Bu", __file__, "--referencia", bank],
            check=True,
            stdout=log,
            stderr=subprocess.STDOUT,
        )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("series", choices=list(SPLITS), nargs="*")
    cli.add_argument("--referencia", choices=list(PLAN))
    cli.add_argument(
        "--fase", choices=("todo", "datos", "cache", "check"), default="todo"
    )
    args = cli.parse_args()
    if args.referencia:
        reference(args.referencia)
        return
    for split in args.series or SPLITS:
        if args.fase in ("todo", "datos"):
            generate(split)
        verify(split)
        if args.fase in ("todo", "cache"):
            with ThreadPoolExecutor(max_workers=3) as pool:
                list(pool.map(_one, [split + s for s in CAMERAS]))


if __name__ == "__main__":
    main()
