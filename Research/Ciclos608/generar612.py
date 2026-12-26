"""Réplica ciega. Los lotes se generan sin ajustar pesos ni umbrales."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

WORK = Path(__file__).resolve().parents[2] / "build/ciclos608"
BANKS = {
    "principal612": (6210000, 1536, "general"),
    "luces612": (6212000, 1024, "otrasLuces"),
    "copias612": (6214000, 384, "copias"),
    "swift612": (64000, 128, "swift"),
}


def swift(name, start, count, work=WORK):
    """Cuadros RGB sintéticos de 1080p que pasan por el extractor de la app."""
    import nativo600
    import replica600

    work = Path(work)
    replica600.WORK = work
    replica600.NAME, replica600.START, replica600.COUNT = name, start, count
    nativo600.BANKS[name] = (start, count)
    dest = work / name
    if not (dest / "plan600.json").is_file():
        replica600.render()
        nativo600.generate(name, work)
    rows = json.loads((dest / "plan600.json").read_bytes())
    if {r["grupo"] for r in rows} != set(range(start, start + count)):
        raise ValueError("Perfiles Swift distintos del plan")
    # La magnitud de un cruce posterior a la ventana solo se guarda en la verdad.
    trials = json.loads((dest / "camara600" / "pruebas.json").read_bytes())
    truth = {t["file"]: t["d"] for t in trials if t["kind"] == "pendiente"}
    for r in rows:
        r["tardio"] = truth.get(r["id"])
    with np.load(dest / "senales600.npz") as f:
        np.savez(
            dest / "raw00000.npz",
            z=f["z"].astype("f"),
            q=f["q"].astype("f"),
            pos=f["position"].astype("f"),
        )
    (work / (name + ".json")).write_text(json.dumps(rows, allow_nan=False))


def simular(name, start, count, kind="general", work=WORK, workers=3):
    """Escribe solo RGB, calidad y pose. Identidad y causas van en otro archivo."""
    from datos602 import generate

    work = Path(work)
    folder = work / name
    folder.mkdir(parents=True, exist_ok=True)
    if kind not in {"general", "otrasLuces", "copias"} or count <= 0:
        raise ValueError("Generador o tamaño no válido")
    rows = []
    with ProcessPoolExecutor(workers) as pool:
        for offset in range(0, count, 128):
            seeds = range(start + offset, start + min(offset + 128, count))
            batch = list(pool.map(generate, [(kind, s) for s in seeds], chunksize=4))
            rows.extend(r for rr, _ in batch for r in rr)
            np.savez(
                folder / f"raw{offset:05}.npz",
                **{
                    k: np.concatenate([a[k] for _, a in batch])
                    for k in ("z", "q", "pos")
                },
            )
    if len(rows) != 8 * count:
        raise ValueError("Faltan ensayos")
    (work / (name + ".json")).write_text(json.dumps(rows, allow_nan=False))
    print(name, "simulaciones", len(rows), flush=True)


def _features(path):
    from extraer602 import signals
    from trayectoria603 import save

    n = signals(path)
    save(path)
    return n


def preparar(name, work=WORK, workers=3):
    """Reproduce 607 y su caché a partir de raw*.npz sin abrir etiquetas."""
    work = Path(work)
    files = sorted((work / name).glob("raw*.npz"))
    if not files:
        raise FileNotFoundError(name)
    with ProcessPoolExecutor(workers) as pool:
        n = sum(pool.map(_features, files))
    print(name, "señales", n, flush=True)
    from decision607 import read607, score607
    from experto604 import features
    from experto604 import predict as expert
    from extraer602 import original
    from pares607 import predict as comparison
    from red604 import predict as neural

    refs, risks, trees, pairs = [], [], [], []
    for path in files:
        suffix = path.stem[3:]
        x = np.load(path.with_name("signal" + suffix + ".npy"))
        c = np.load(path.with_name("curve" + suffix + ".npy"))
        ref = original(x[:, :, :32].copy())
        refs.append(ref)
        np.savez(path.with_name("ref" + suffix + ".npz"), **ref)
        for i in range(0, len(x), 512):
            sel = slice(i, i + 512)
            a, b, f = x[sel], c[sel], ref["f"][sel]
            risks.append(np.stack([neural(a, b, f, k) for k in range(4)], axis=1))
            trees.append(expert(features(a, b, {"f": f})))
            pairs.append(comparison(a, b, f))
    r = {k: np.concatenate([v[k] for v in refs]) for k in refs[0]}
    z, p, comp = map(np.concatenate, (risks, trees, pairs))
    np.savez(work / (name + "_ref.npz"), **r)
    for k, arr in (("risk", z), ("arbol", p), ("par", comp)):
        if len(arr) != n or not np.isfinite(arr).all():
            raise ValueError("Salida del lector incompatible")
        np.save(work / (name + "_" + k + ".npy"), arr)
    t, score, valid = score607(r, z, p, comp)
    d = read607(r, z, p, comp)
    if np.isfinite(d[~r["valid"]]).any():
        raise ValueError("607 midió una captura rechazada")
    np.savez(work / (name + "_607.npz"), t=t, score=score, valid=valid, d=d)
    print(name, "607 listo", flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("series", nargs="*", help="Por omisión los cuatro bancos")
    cli.add_argument("--workers", type=int, default=3)
    cli.add_argument("--fase", choices=("todo", "simular", "base"), default="todo")
    args = cli.parse_args()
    for name in args.series or BANKS:
        if name not in BANKS:
            cli.error(f"Serie desconocida {name}")
        start, count, kind = BANKS[name]
        if args.fase != "base":
            if kind == "swift":
                swift(name, start, count)
            else:
                simular(name, start, count, kind, workers=args.workers)
        if args.fase != "simular":
            preparar(name, workers=args.workers)


if __name__ == "__main__":
    main()
