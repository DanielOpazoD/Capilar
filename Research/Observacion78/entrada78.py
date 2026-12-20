"""Extrae observaciones anteriores al corte de contraste de 74.

Con entorno de Frontera77 activo, ejecutar python entrada78.py ciega77 replica77.
Cada registro corresponde a una película donde existe q. Una fila sin q se
trata como abstención en el denominador completo, nunca como entrada de ceros.
Se excluyen metadatos clínicos y respuestas del archivo de rasgos. Usar key para
el enlace posterior, nunca como variable. start siempre es el tiempo estimado.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import numpy as np

BUILD = Path(__file__).resolve().parents[2] / "build"
DEST = BUILD / "r78" / "entrada"
FIELDS = [
    "start",
    "legacy",
    "initial",
    "snr",
    "drop",
    "noise",
    "clip",
    "stable",
    "support",
    "quality",
    "regions",
    "delta",
    "interrupted",
]


def read(p):
    return json.loads(p.read_text())


def digest(p):
    with p.open("rb") as f:
        h = sha256()
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
        return h.hexdigest()


def single(path, row):
    """Para Lector77.muestra. Requiere una retirada estimada y observaciones reales."""
    if row.get("quality74") is None:
        return None
    from paquete71 import sensors
    from textura71 import extract

    obs = row["obs"]
    assert abs(row["quality74"]["start"] - row["seg"]["start"]) < 1e-6
    native = extract(path, row["seg"], row["points"])
    x = sensors(native[None], obs["clean"], obs["vis"])[0]
    if x.shape != (38, 13, 24) or not np.isfinite(x).all():
        raise ValueError("Datos de entrada no válidos")
    return x


def early(job):
    """Repetir una alteración óptica definida en 74 sin consultar su decisión."""
    base, g, stratum, seed, mode, key, start = job
    folder = base / g / stratum
    source = read(folder / f"{seed}.json")[1]
    assert key == source["key"] + "-" + mode and mode in ("pulso", "cromatica")
    clip = folder / "clips" / (source["key"] + ".mp4")
    assert digest(clip) == source["sha"]
    import cv2 as cv
    from controles_b74 import model
    from luz_temprana74 import Early

    reader = model()
    # Solo el generador del estímulo necesita el inicio verdadero y las coordenadas.
    # Se estima la retirada de nuevo a partir de la secuencia transformada.
    with patch.object(cv, "VideoCapture", lambda path: Early(path, mode, source)):
        r = reader.analizar(clip)
        assert abs(start - r["seg"]["start"]) < 1e-6
        data = single(clip, r)
    assert data is not None
    return key, data


def original(folder, arm, seed, records):
    """Los archivos de 72 conservan todas las zonas, incluso las rechazadas en 74."""
    from paquete71 import sensors

    file = folder / "puntos" / arm / str(seed)
    meta = read(file.with_suffix(".json"))
    with np.load(file.with_suffix(".npz"), allow_pickle=False) as arr:
        data = sensors(arr["native"][:, 0], arr["clean"][:, 0], arr["vis"][:, 0])
    assert len(meta) == len(data) == 6
    for a, z in zip(meta, data, strict=True):
        r = records.get(a["key"])
        if r is not None:
            assert a["nuevo"] == "ok" and abs(a["start"] - r["q"]["start"]) < 1e-6
            yield a["key"], z


def process(g, pool):
    if not g.isalnum() or not g.endswith(("75", "76", "77", "78")):
        raise ValueError("Nombre de cohorte no compatible")
    root = BUILD / ("r" + g[-2:])
    folder = root / g
    ref = root / "referencia" / (g + ".json")
    manifest = read(ref)
    refdata = ref.with_suffix(".npy")
    assert digest(refdata) == manifest["digest"]
    data = np.load(refdata, mmap_mode="r", allow_pickle=False)
    rows = manifest["rows"]
    assert all(r["group"] == g for r in rows)
    assert len({r["key"] for r in rows}) == len(rows)
    records = {r["key"]: r for r in rows if r["q"]}
    arms = {r["seed"]: r["name"] for r in rows if r["name"] in ("examen", "replica")}
    jobs = []
    values = {}
    audit = set()
    for key, r in records.items():
        if r["name"] != "temprana":
            continue
        mode = r["mode"]
        if "index" in r:
            values[key] = data[r["index"]]
            if mode in audit:
                continue
            audit.add(mode)
        jobs.append((root, g, arms[r["seed"]], r["seed"], mode, key, r["q"]["start"]))
    futures = [pool.submit(early, job) for job in jobs]
    print(
        g,
        "total",
        len(rows),
        "con señal",
        len(records),
        "relecturas",
        len(jobs),
        flush=True,
    )
    for seed, arm in arms.items():
        values.update(original(folder, arm, seed, records))
    for key, r in records.items():
        if r["name"] == "reto":
            path = folder / "reto" / (key + ".npy")
            values[key] = np.load(path, allow_pickle=False)
    for i, f in enumerate(futures):
        key, d = f.result()
        if key in values:
            np.testing.assert_array_equal(values[key], d)
        else:
            values[key] = d
        if (i + 1) % 50 == 0:
            print(g, i + 1, "/", len(jobs), flush=True)
    assert values.keys() == records.keys()
    selected = list(records.values())
    x = np.stack([values[k] for k in records])
    assert x.dtype == np.float16 and x.shape == (len(selected), 38, 13, 24)
    assert np.isfinite(x).all()
    had74 = np.array(["index" in r for r in selected])
    idx = [r["index"] for r in selected if "index" in r]
    assert idx == list(range(len(data)))
    np.testing.assert_array_equal(x[had74], data)
    fields = {k: np.array([r["q"][k] for r in selected]) for k in FIELDS}
    assert all(np.isfinite(a).all() for a in fields.values())
    for k in ("key", "name", "seed"):
        fields[k] = np.array([r[k] for r in selected])
    dest = DEST / f"{g}.npz"
    partial = dest.with_suffix(".part.npz")
    np.savez(partial, x=x, had74=had74, **fields)
    partial.replace(dest)
    summary = {
        "group": g,
        "total": len(rows),
        "retained": len(selected),
        "absent": len(rows) - len(selected),
        "before": len(data),
        "additional": len(selected) - len(data),
        "reread": len(jobs),
        "duplicate_checks": len(audit),
        "source": digest(ref),
        "sha256": digest(dest),
    }
    dest.with_suffix(".json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("groups", nargs="+")
    p.add_argument("--workers", type=int, default=4)
    opts = p.parse_args()
    DEST.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=opts.workers) as workers:
        for g in opts.groups:
            process(g, workers)
