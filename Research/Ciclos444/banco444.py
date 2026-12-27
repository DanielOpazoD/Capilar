"""Banco de Capilar 444. Diseño pareado de seis condiciones por mano."""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "build" / "ciclos444" / "banco"
GROUPS = {
    "desarrollo": range(31013001, 31013025),
    "examen": range(31014001, 31014033),
    "replica": range(31015001, 31015033),
}
LIMITS = (0.70, 0.80, 0.85, 0.88, 0.89, 0.895)
FRAMES = ((45, 179), (180, 209), (210, 239), (240, 255))
CASES = ("llega", "detenida", "nula")


def design(seed):
    """Mismos factores de cámara y tejido para los seis miembros de una mano."""
    import numpy as np

    tag = next(k for k, v in GROUPS.items() if seed in v)
    collection = GROUPS[tag]
    group = list(GROUPS).index(tag)
    j = seed - collection.start
    phase, band = divmod(j, 4)
    count = len(collection) // 4
    a, b = FRAMES[band]
    rng = np.random.default_rng([444, group, band])
    slot = rng.permutation(count)[phase]
    frame = a + (b + 1 - a) * (slot + rng.uniform(0.02, 0.98)) / count

    # Balancear cada factor por banda, sin asociarlo a un desenlace.
    def varied():
        return int(rng.permutation(count)[phase]) % 2

    return {
        "tag": tag,
        "band": band,
        "goal": int(frame) / 30,
        "limit": LIMITS[(phase + band + 2 * group) % len(LIMITS)],
        "family": ("hill", "doble")[varied()],
        "light": ("estable", "descenso")[varied()],
        "motion": varied(),
        "crf": (18, 28)[varied()],
        "contrast": (1.1, 2.65)[varied()],
        "arm": 2 * varied(),
    }


def labels(recovery):
    """Primer cuadro a cada nivel. Un control sin blanqueamiento carece de denominador."""
    import numpy as np

    keys = np.arange(120, 191) / 2
    if recovery is None:
        return {str(x): None for x in keys}
    y = np.asarray(recovery)
    assert y.shape == (301,) and np.isfinite(y).all()
    assert y[0] == 0 and y[-1] <= 1 and (np.diff(y) >= 0).all()
    frames = np.searchsorted(y, keys / 100 - 1e-10)
    return {str(x): int(i) / 30 if i <= 300 else None for x, i in zip(keys, frames)}


def renderer():
    import escenas366 as s

    s.SETS = GROUPS
    s.B = ROOT
    s.init()


def make(seed):
    import subprocess
    from types import SimpleNamespace
    from unittest.mock import patch

    import banco69
    import numpy as np
    from banco323 import g
    from banco354 import curve
    from factorial362 import Branch

    dst = ROOT / f"meta/{seed}.json"
    if dst.exists():
        validate(seed)
        return seed
    p = design(seed)
    first = GROUPS[p["tag"]].start
    g.SEEDS = range(first, first + 96)
    g.setup()
    b = g.base
    cfg, h, _, _ = next(b.series(b.NAME, seed))
    h.baseMaps = {}
    assert h.target != h.other and cfg["fps"] == 30 and cfg["wave"]
    # Evitar que la presencia de un foco en el objetivo delate un control nulo.
    cfg.update(hand=seed, arm90=p["arm"], exposure81=1.0, crf=p["crf"])
    assert not any(cfg[k] for k in ("spec", "sweep", "shine62", "flare"))
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    t = np.arange(-n, 301) / 30
    k = p["light"], p["motion"], p["crf"]
    rows = []
    for case in CASES:
        stop = case == "detenida"
        family = "nula" if case == "nula" else p["family"]
        pair = sha256(f"444.{seed}.{case}".encode()).hexdigest()[:24]
        params = dict(
            cfg,
            goal=p["goal"] if case == "llega" else None,
            virtual=p["goal"],
            tissue81=p["contrast"],
            family=family,
            case="parada" if stop else "lento",
            mode="brusca" if stop else "completa",
            soft=0.0,
            ceiling=1 - p["limit"] if stop else 0,
        )
        if case == "nula":
            params.update(case="nulo", mode="nulo", law61="nulo")
        for neighbor in (False, True):
            name = sha256(f"{pair}.{neighbor}".encode()).hexdigest()[:24]
            r = dict(params, key=name, neighbor=neighbor)
            zones, _, _, d, goal = curve(h, r, t)
            if case == "nula":
                assert np.max(abs(zones)) < 1e-7 and np.max(abs(d)) < 1e-7
                recovery = None
            else:
                recovery = np.clip(1 - d[n:], 0, 1).round(10).tolist()
            crossings = labels(recovery)
            assert crossings["90.0"] == goal == r["goal"]
            if stop:
                assert recovery[-1] == p["limit"]
            path = ROOT / "clips" / (name + ".mp4")
            pipe = Branch({k: path}, h.rest.shape, n, seed, pos, tag="examen")
            pipe.rates = [p["crf"]]
            cam = b.sim.Shade(r, h)
            cam.refine = True
            with patch.object(
                banco69,
                "subprocess",
                SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
            ):
                obs = b.paint(h, r, ROOT / "clips", cam, curve)
            assert pipe.index == n + 301
            rows.append(
                {
                    "key": name,
                    "seed": seed,
                    "slot": int(stop),
                    "match": 0,
                    "band": p["band"],
                    "family": family,
                    "light": p["light"],
                    "motion": p["motion"],
                    "crf": p["crf"],
                    "contrast": p["contrast"],
                    "glove": bool(obs["glove"]),
                    "start": n / 30,
                    "T": goal,
                    "limit": p["limit"] if stop else None,
                    "case": case,
                    "raw": pipe.raw.hexdigest(),
                    "feed": pipe.feed[k].hexdigest(),
                    "sha": sha256(path.read_bytes()).hexdigest(),
                    "latent": np.interp(0.5 + 0.25 * np.arange(38), t, d)
                    .round(7)
                    .tolist(),
                    "neighbor": neighbor,
                    "pair": pair,
                    "recovery": recovery,
                    "crossings": crossings,
                    "target": int(h.target),
                    "other": int(h.other),
                    "fingers": int(h.n),
                    "neighbor_T": float(r["other"]) if neighbor else None,
                }
            )
    validate(seed, rows)
    tmp = dst.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(dst)
    return seed


def validate(seed, rows=None):
    p = design(seed)
    if rows is None:
        rows = json.loads((ROOT / f"meta/{seed}.json").read_text())
    assert len(rows) == 6
    for r in rows:
        assert r["seed"] == seed and r["target"] != r["other"]
        assert r["T"] == (p["goal"] if r["case"] == "llega" else None)
        assert r["limit"] == (p["limit"] if r["case"] == "detenida" else None)
        assert r["family"] == ("nula" if r["case"] == "nula" else p["family"])
        assert all(r[k] == p[k] for k in ("band", "light", "motion", "crf", "contrast"))
        assert (r["recovery"] is None) == (r["case"] == "nula")
        assert (
            r["crossings"] == labels(r["recovery"]) and r["crossings"]["90.0"] == r["T"]
        )
        assert (
            r["sha"]
            == sha256((ROOT / "clips" / (r["key"] + ".mp4")).read_bytes()).hexdigest()
        )
    for i, case in enumerate(CASES):
        a, b = rows[2 * i : 2 * i + 2]
        assert not a["neighbor"] and b["neighbor"] and a["case"] == case
        assert a["raw"] != b["raw"]
        ignore = {"key", "sha", "feed", "raw", "neighbor", "neighbor_T"}
        assert all(a[k] == b[k] for k in a if k not in ignore)
    return rows


def cache(tag):
    if tag not in GROUPS:
        raise ValueError(tag)
    return ROOT / "prueba"


def inputs(tag):
    """Tres escenarios de luz, con las mismas posiciones que read(tag)."""
    import numpy as np

    with np.load(cache(tag) / f"inputs_{tag}.npz", allow_pickle=False) as f:
        return {k: (f[k + "_x"], f[k + "_v"]) for k in ("std", "minus", "plus")}


def profiles(tag):
    """Observaciones previas a las redes, cotejadas sin usar desenlaces."""
    import numpy as np

    rows = json.loads((cache(tag) / f"tabla_{tag}.json").read_text())
    digest = sha256("".join(r["key"] + r["sha"] for r in rows).encode()).hexdigest()
    with np.load(ROOT / f"perfil_{tag}.npz", allow_pickle=False) as f:
        assert f["proof"].item() == digest
        return {k: f[k] for k in f if k != "proof"}


def read(*tags):
    """Lectura para evaluación tras fijar el nuevo modelo. Incluye etiquetas."""
    result = []
    for tag in tags or GROUPS:
        cache(tag)
        rr = json.loads((ROOT / "prueba" / f"salida_{tag}.json").read_text())
        reference = json.loads((cache(tag) / f"tabla_{tag}.json").read_text())
        for r, w in zip(rr, reference, strict=True):
            assert r["tag"] == tag and r["key"] == w["key"] and r["sha"] == w["sha"]
        result.extend(rr)
    return result


def verify_identity(*tags):
    import csv

    tags = tags or GROUPS
    seeds, keys, hashes = set(), set(), set()
    for tag in tags:
        for seed in GROUPS[tag]:
            assert seed not in seeds
            seeds.add(seed)
            for r in validate(seed):
                assert r["key"] not in keys
                keys.add(r["key"])
                hashes.add(r["sha"])
    text_seeds = set(map(str, seeds))
    for path in sorted(Path(__file__).resolve().parents[1].glob("Ciclos*/[EC]*.csv")):
        if path.parent.name == "Ciclos444" or not path.stem.startswith(
            ("Evaluacion", "Confirmacion")
        ):
            continue
        with path.open() as file:
            for old in csv.DictReader(file):
                assert old.get("seed") not in text_seeds
                assert old.get("key") not in keys and old.get("sha") not in hashes


def extract():
    import capturar354

    capturar354.B = ROOT
    capturar354.init()


def capture(job):
    import capturar354
    from banco442 import reuse_hashes
    from cuadros390 import reuse

    with reuse(), reuse_hashes():
        return capturar354.process(("base", job))


def paired(rows):
    # El emparejamiento de 367 no distinguía la intervención en el vecino.
    # Solo se agrega la referencia al hermano después de la inferencia.
    lookup = {(r["seed"], r["neighbor"], r["case"]): i for i, r in enumerate(rows)}
    assert len(lookup) == len(rows)
    return [
        (i, lookup[r["seed"], r["neighbor"], "detenida"])
        for i, r in enumerate(rows)
        if r["case"] == "llega"
    ]


def build_profiles(tags):
    from unittest.mock import patch

    import banco366

    banco366.B, banco366.SETS = ROOT, GROUPS

    import banco360
    import observabilidad360 as o
    import perfiles366 as profiles366
    import torch
    from revision370 import verify

    # Mantener las tres particiones como material nuevo en la misma carpeta.
    profiles366.NEWNAMES[:] = list(GROUPS)
    profiles366.cache_dir = cache
    import explorar368
    import intermedio368

    verify()
    verify_identity(*tags)
    torch.set_num_threads(1)
    banco360.SETS = GROUPS
    o.B = ROOT
    with ProcessPoolExecutor(2, initializer=o.init) as pool:
        for tag in tags:
            q = dict(pool.map(o.extract, o.jobs(tag)))
            (ROOT / f"calidad_{tag}.json").write_text(json.dumps(q, allow_nan=False))
            intermedio368.process(tag)
            with patch.object(explorar368, "pairs", paired):
                explorar368.render(tag)
            assert (
                len(read(tag))
                == len(inputs(tag)["std"][0])
                == len(profiles(tag)["valid"])
            )
            print(tag, "ok", flush=True)


def pipeline(mode, tags):
    if mode == "capture":
        import capturar354
        import serie342
        from sello232 import verify

        verify()
        serie342.B, serie342.SETS = ROOT, GROUPS
        with (
            ProcessPoolExecutor(
                int(os.getenv("CAP_COLOR", "2")), initializer=extract
            ) as color,
            ProcessPoolExecutor(
                int(os.getenv("CAP_CPU", "5")), initializer=extract
            ) as readers,
        ):
            for tag in tags:
                jobs = []
                for job in serie342.jobs(tag):
                    jobs.append(color.submit(capturar354.process, ("fotos", job)))
                    jobs.append(readers.submit(capture, job))
                for i, f in enumerate(as_completed(jobs), 1):
                    f.result()
                    if i % 40 == 0 or i == len(jobs):
                        print(tag, i, flush=True)
        verify_identity(*tags)
        verify()
    elif mode == "profiles":
        build_profiles(tags)
    else:
        raise ValueError(mode)


def main():
    assert __debug__
    mode = sys.argv[1]
    tags = sys.argv[2:] or list(GROUPS)
    for folder in ("clips", "meta", "base", "fotos"):
        (ROOT / folder).mkdir(exist_ok=True, parents=True)
    if mode == "render":
        with ProcessPoolExecutor(
            int(os.getenv("CAP_RENDER", "10")), initializer=renderer
        ) as pool:
            for tag in tags:
                for k in pool.map(make, GROUPS[tag]):
                    print(k, flush=True)
    else:
        pipeline(mode, tags)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("No desactivar las aserciones")
    main()
