"""Confirmación independiente y pequeña de la variante de fecha aislada."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import json, sys, hashlib

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parents[1] / "build/ciclos222/extra"
SEEDS = list(range(12400001, 12400017)) + list(range(12500001, 12500049, 3))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def init(stress):
    import banco168 as b, generar168 as g

    if not stress:
        b.init()
        return
    g.ROOT = OUT / "estres"
    g.FOLDER = g.ROOT / "reto"
    g.SEEDS = range(12500001, 12500097)
    g.setup()
    g.base.init()


def generate(seed):
    import banco168 as b, generar168 as g, capturar82

    if seed > 12500000:
        g.setup()
        capturar82.HOME = g.base.sim.ROOT = g.ROOT
        g.work(seed)
    else:
        b.C = OUT
        b.SETS = {
            "173": {
                "prueba": range(12400001, 12400017),
                "testigo": range(12400101, 12400117),
            }
        }
        b.hand(("173", "prueba", seed))
    return seed


def cases():
    for seed in SEEDS:
        rel = "estres/reto" if seed > 12500000 else "173/prueba"
        folder = OUT / rel
        for r in json.loads((folder / f"{seed}.json").read_text()):
            path = folder / "clips" / (r["key"] + ".mp4")
            assert digest(path) == r["sha"]
            yield r, path


def evaluate(arg):
    from lector226 import analyze
    from respaldo226 import bounded

    r, path = arg
    result = analyze(path)
    out = {k: r[k] for k in ("seed", "key", "T", "start", "sha")}
    for k in ("214", "220", "226"):
        out[k] = result[k]
    out["fecha"] = bounded(out)
    return out


if __name__ == "__main__":
    files = ["respaldo226.py", "adicional.py", "Sello.json", "Adicional.md"]
    manifest = {k: digest(ROOT / k) for k in files}
    marker = ROOT / "SelloAdicional.json"
    if sys.argv[1] == "generar":
        if not marker.exists():
            marker.write_text(json.dumps(manifest, indent=1) + "\n")
        assert manifest == json.loads(marker.read_text())
        for k in [
            "173/prueba/clips",
            "173/raw",
            "estres/raw",
            "estres/reto/clips",
            "estres/audit",
        ]:
            (OUT / k).mkdir(exist_ok=True, parents=True)
        for stress in [False, True]:
            with ProcessPoolExecutor(8, initializer=init, initargs=(stress,)) as pool:
                todo = [
                    pool.submit(generate, seed)
                    for seed in SEEDS
                    if (seed > 12500000) == stress
                ]
                for job in as_completed(todo):
                    print(job.result(), flush=True)
    elif sys.argv[1] == "leer":
        from sello226 import verify

        verify()
        assert manifest == json.loads(marker.read_text())
        clip = list(cases())
        assert len(clip) == 288 and len({r["key"] for r, p in clip}) == 288
        with ProcessPoolExecutor(6) as pool:
            results = list(pool.map(evaluate, clip))
        (ROOT / "Adicional.json").write_text(
            json.dumps(results, indent=1, allow_nan=False) + "\n"
        )
