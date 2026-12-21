"""Confirmación independiente y pequeña de la vía de concordancia óptica."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import json, sys, hashlib

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parents[1] / "build/ciclos228/extra"
SEEDS = list(range(13400001, 13400033)) + list(range(13500001, 13500097, 3))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def init(stress):
    import banco168 as b, generar168 as g

    if not stress:
        b.init()
        return
    g.ROOT = OUT / "estres"
    g.FOLDER = g.ROOT / "reto"
    g.SEEDS = range(13500001, 13500097)
    g.setup()
    g.base.init()


def generate(seed):
    import banco168 as b, generar168 as g, capturar82

    if seed > 13500000:
        g.setup()
        capturar82.HOME = g.base.sim.ROOT = g.ROOT
        g.work(seed)
    else:
        b.C = OUT
        b.SETS = {
            "173": {
                "prueba": range(13400001, 13400033),
                "testigo": range(13400101, 13400133),
            }
        }
        b.hand(("173", "prueba", seed))
    return seed


def cases():
    for seed in SEEDS:
        rel = "estres/reto" if seed > 13500000 else "173/prueba"
        folder = OUT / rel
        for r in json.loads((folder / f"{seed}.json").read_text()):
            path = folder / "clips" / (r["key"] + ".mp4")
            assert digest(path) == r["sha"]
            yield r, path


def bridge(r):
    if r["220"]:
        return r["226"] or r["220"]
    return r["226"] if r["226"] and r["raw"] > 0 else None


def evaluate(arg):
    from lector232 import analyze

    r, path = arg
    result = analyze(path)
    out = {k: r[k] for k in ("seed", "key", "T", "start", "sha")}
    for k in ("220", "226", "232"):
        out[k] = result[k]
    out["raw"] = result.get("checks232", [None])[0]
    out["puente"] = bridge(out)
    return out


if __name__ == "__main__":
    files = ["puente.py", "Sello.json", "Puente.md"]
    manifest = {k: digest(ROOT / k) for k in files}
    marker = ROOT / "SelloPuente.json"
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
                    if (seed > 13500000) == stress
                ]
                for job in as_completed(todo):
                    print(job.result(), flush=True)
    elif sys.argv[1] == "leer":
        from sello232 import verify

        verify()
        assert manifest == json.loads(marker.read_text())
        clip = list(cases())
        assert len(clip) == 576 and len({r["key"] for r, p in clip}) == 576
        with ProcessPoolExecutor(6) as pool:
            results = list(pool.map(evaluate, clip))
        (ROOT / "Extra.json").write_text(
            json.dumps(results, indent=1, allow_nan=False) + "\n"
        )
