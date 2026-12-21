"""Confirmación independiente y pequeña de la vía de concordancia temporal."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import json, sys, hashlib

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parents[1] / "build/ciclos234/extra"
SEEDS = list(range(14400001, 14400033)) + list(range(14500001, 14500097, 3))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def init(stress):
    import banco168 as b, generar168 as g

    if not stress:
        b.init()
        return
    g.ROOT = OUT / "estres"
    g.FOLDER = g.ROOT / "reto"
    g.SEEDS = range(14500001, 14500097)
    g.setup()
    g.base.init()


def generate(seed):
    import banco168 as b, generar168 as g, capturar82

    if seed > 14500000:
        g.setup()
        capturar82.HOME = g.base.sim.ROOT = g.ROOT
        g.work(seed)
    else:
        b.C = OUT
        b.SETS = {
            "173": {
                "prueba": range(14400001, 14400033),
                "testigo": range(14400101, 14400133),
            }
        }
        b.hand(("173", "prueba", seed))
    return seed


def cases():
    for seed in SEEDS:
        rel = "estres/reto" if seed > 14500000 else "173/prueba"
        folder = OUT / rel
        for r in json.loads((folder / f"{seed}.json").read_text()):
            path = folder / "clips" / (r["key"] + ".mp4")
            assert digest(path) == r["sha"]
            yield r, path


def consensus(r):
    if r["232"] and not r["220"]:
        return r["232"]
    count = sum(bool(r[k]) for k in ("f25", "f50", "f100"))
    return (r["232"] or r["238"]) if count >= 2 else None


if __name__ == "__main__":
    names = ["concordancia.py", "Concordancia.md", "Sello.json"]
    seal = {k: digest(ROOT / k) for k in names}
    marker = ROOT / "SelloExtra.json"
    if not marker.exists():
        with marker.open("x") as f:
            f.write(json.dumps(seal, indent=1) + "\n")
    assert seal == json.loads(marker.read_text())
    stress = sys.argv[1] == "estres"
    assert sys.argv[1] in ("173", "estres")
    for k in (
        "173/prueba/clips",
        "173/raw",
        "estres/raw",
        "estres/reto/clips",
        "estres/audit",
    ):
        (OUT / k).mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(6, initializer=init, initargs=(stress,)) as pool:
        todo = [
            pool.submit(generate, seed) for seed in SEEDS if (seed > 14500000) == stress
        ]
        for job in as_completed(todo):
            print(job.result(), flush=True)
