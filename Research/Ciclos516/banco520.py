"""Banco de Capilar 520. Diseño pareado de nueve condiciones por mano."""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "build" / "ciclos516" / "banco"
GROUPS = {
    "desarrollo": range(31064001, 31064009),
    "examen": range(31065001, 31065017),
    "replica": range(31066001, 31066017),
    "extra": range(31067001, 31067017),
}
CRFS = (0, 18, 28)
LIMITS = (0.89, 0.895) * 4
# Seis de cada ocho estratos alrededor de 8 s. Los extremos rotan por serie.
RANGES = {
    "desarrollo": (
        (90, 209),
        (210, 221),
        (222, 231),
        (232, 239),
        (240, 244),
        (245, 249),
        (250, 255),
        (256, 285),
    ),
    "examen": (
        (60, 179),
        (210, 219),
        (220, 229),
        (230, 239),
        (240, 244),
        (245, 250),
        (251, 255),
        (256, 269),
    ),
    "replica": (
        (180, 209),
        (210, 224),
        (225, 233),
        (234, 239),
        (240, 243),
        (244, 248),
        (249, 255),
        (270, 285),
    ),
    "extra": (
        (105, 209),
        (210, 217),
        (218, 227),
        (228, 239),
        (240, 246),
        (247, 251),
        (252, 255),
        (256, 285),
    ),
}
CASES = ("llega", "detenida", "nula")


def design(seed):
    """Factorial en bloques de ocho. Cada sorteo tiene una fuente independiente."""
    import numpy as np

    tag = next(g for g, v in GROUPS.items() if seed in v)
    i = list(GROUPS).index(tag)
    count = len(GROUPS[tag]) // 8
    row = np.random.default_rng([520, i]).permutation(8 * count)[
        seed - GROUPS[tag].start
    ]
    block, cell = divmod(int(row), 8)
    a, b = RANGES[tag][cell]
    time = np.random.default_rng([520, i, cell, 1])
    rank = int(time.permutation(count)[block])
    lo = a + (b - a + 1) * rank // count
    hi = a + (b - a + 1) * (rank + 1) // count
    frame = int(time.integers(lo, hi))
    # Reservar las columnas 1 y 2 al movimiento y la 3 a su interacción.
    factorial = np.random.default_rng([520, i, 2])
    columns = [1, 2, *factorial.permutation([4, 5, 6, 7])]
    signs = factorial.integers(0, 2, size=6)
    signs[1] = signs[0] ^ (i % 2)
    motion, arm, family, light, contrast, neighbor = [
        int((int(c & cell).bit_count() + bit + block) % 2)
        for c, bit in zip(columns, signs)
    ]
    level = np.random.default_rng([520, i, 3]).permutation(LIMITS)[cell]
    limit = LIMITS[int(level == 0.895) ^ (block % 2)]
    return {
        "tag": tag,
        "band": int(frame >= 225) + int(frame >= 240) + int(frame > 255),
        "cell": cell,
        "goal": frame / 30,
        "limit": limit,
        "family": ("weibull", "doble")[family],
        "light": (
            ("estable", "descenso"),
            ("estable", "descenso"),
            ("inversa", "rebote"),
            ("estable", "rebote"),
        )[i][light],
        "motion": motion,
        "contrast": (1.1, 2.65)[contrast],
        "arm": 2 * arm,
        "neighbor": bool(neighbor),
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


def curve(h, r, t):
    """Weibull de latencias locales y formas entre 0,85 y 1,70, o familia anterior."""
    import numpy as np
    from scipy.optimize import brentq
    from banco354 import curve as reference

    if r["family"] != "weibull":
        return reference(h, r, t)
    _, ix, w, _, _ = reference(
        h,
        dict(
            r,
            family="origen",
            goal=r["virtual"],
            case="lento",
            mode="completa",
            ceiling=0,
        ),
        t,
    )
    weights = np.bincount(ix, weights=w, minlength=13)
    rng = np.random.default_rng([5201, r["hand"]])
    lag = rng.uniform(0.04, 0.42, 13)
    scale = rng.uniform(0.75, 1.25, 13)
    exponent = rng.uniform(0.85, 1.70, 13)

    def residual(time, tau):
        z = np.maximum(np.asarray(time)[..., None] - lag, 0) / (tau * scale)
        return np.exp(-(z**exponent))

    tau = brentq(lambda x: float(residual(r["virtual"], x) @ weights) - 0.1, 0.01, 100)
    y = residual(t, tau)
    if r["ceiling"]:
        cut = brentq(
            lambda x: float(residual(x, tau) @ weights) - r["ceiling"], 0, r["virtual"]
        )
        y[t >= cut] = residual(cut, tau)
    return y, ix, w, y @ weights, r["goal"]


def make(seed):
    import subprocess
    from types import SimpleNamespace
    from unittest.mock import patch

    import banco69
    import numpy as np
    from banco323 import g
    import factorial362
    from factorial362 import Branch

    class Triple(Branch):
        def __enter__(self):
            try:
                for key, path in self.paths.items():
                    args = list(self.cmd[:-1])
                    args[args.index("-crf") + 1] = str(key[-1])
                    if key[-1] == 0:
                        args[args.index("libx264")] = "libx264rgb"
                        args[args.index("yuv420p")] = "rgb24"
                    self.streams[key] = self.stack.enter_context(
                        subprocess.Popen([*args, str(path)], stdin=subprocess.PIPE)
                    )
                return self
            except BaseException:
                self.stack.close()
                raise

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
    cfg.update(hand=seed, arm90=p["arm"], exposure81=1.0, crf=18)
    assert not any(cfg[k] for k in ("spec", "sweep", "shine62", "flare"))
    pos = b.sim.material(h, cfg)[0][0]
    n = round(cfg["start"] * 30)
    t = np.arange(-n, 301) / 30
    neighbor = p["neighbor"]
    ref = {}
    rows = []
    for case in CASES:
        stop = case == "detenida"
        family = "nula" if case == "nula" else p["family"]
        pair = sha256(f"520.{seed}.{case}".encode()).hexdigest()[:24]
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
        names = {
            level: sha256(f"{pair}.{level}".encode()).hexdigest()[:24] for level in CRFS
        }
        name = names[18]
        r = dict(params, key=name, neighbor=neighbor)
        zones, ix, w, d, goal = curve(h, r, t)
        if case != "nula":
            weights = np.bincount(ix, weights=w, minlength=13)
            other = ref.setdefault("weights", weights)
            assert np.allclose(other, weights) and weights.shape == (13,)
            assert abs(weights.sum() - 1) < 1e-7
            ref[case] = np.clip(1 - zones[n:], 0, 1)
            assert ref[case].shape == (301, 13)
            assert np.allclose(ref[case] @ weights, 1 - d[n:], rtol=0, atol=1e-7)
        if case == "nula":
            assert np.max(abs(zones)) < 1e-7 and np.max(abs(d)) < 1e-7
            recovery = None
        else:
            recovery = np.clip(1 - d[n:], 0, 1).round(10).tolist()
        crossings = labels(recovery)
        assert crossings["90.0"] == goal == r["goal"]
        if stop:
            assert recovery[-1] == p["limit"]
        paths = {
            (p["light"], p["motion"], level): ROOT / "clips" / (name + ".mp4")
            for level, name in names.items()
        }
        pipe = Triple(paths, h.rest.shape, n, seed, pos, tag=p["tag"])
        # Solo cambia la tabla aplicada por Branch a los tres códecs simultáneamente.
        factorial362.LEVELS = ((p["light"],), (0, 1), CRFS)
        pipe.rates = CRFS
        cam = b.sim.Shade(r, h)
        cam.refine = True
        with patch.object(
            banco69,
            "subprocess",
            SimpleNamespace(PIPE=subprocess.PIPE, Popen=pipe.spawn),
        ):
            obs = b.paint(h, r, ROOT / "clips", cam, curve)
        assert pipe.index == n + 301
        assert len({v.hexdigest() for v in pipe.feed.values()}) == 1
        decoded = decode_rgb(paths[p["light"], p["motion"], 0], pipe.index)
        assert decoded == pipe.feed[p["light"], p["motion"], 0].hexdigest()
        for k, path in paths.items():
            name = path.stem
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
                    "crf": k[-1],
                    "cell": p["cell"],
                    "frames": pipe.index,
                    "decodedRGB": decoded if k[-1] == 0 else None,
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
    np.savez_compressed(ROOT / f"zonas/{seed}.npz", **ref)
    validate(seed, rows)
    tmp = dst.with_suffix(".tmp")
    tmp.write_text(json.dumps(rows, allow_nan=False))
    tmp.replace(dst)
    return seed


def decode_rgb(path, frames):
    """Verificación RGB con el mismo decodificador OpenCV del lector."""
    import cv2 as cv

    movie = cv.VideoCapture(str(path))
    digest = sha256()
    n = 0
    try:
        assert movie.isOpened() and abs(movie.get(cv.CAP_PROP_FPS) - 30) < 1e-5
        while True:
            ok, bgr = movie.read()
            if not ok:
                break
            digest.update(cv.cvtColor(bgr, cv.COLOR_BGR2RGB))
            n += 1
    finally:
        movie.release()
    assert n == frames
    return digest.hexdigest()


def validate(seed, rows=None):
    p = design(seed)
    if rows is None:
        rows = json.loads((ROOT / f"meta/{seed}.json").read_text())
    assert len(rows) == 9
    for r in rows:
        assert r["seed"] == seed and r["target"] != r["other"]
        assert r["T"] == (p["goal"] if r["case"] == "llega" else None)
        assert r["limit"] == (p["limit"] if r["case"] == "detenida" else None)
        assert r["family"] == ("nula" if r["case"] == "nula" else p["family"])
        assert all(
            r[k] == p[k]
            for k in ("band", "cell", "light", "motion", "neighbor", "contrast")
        )
        assert (r["recovery"] is None) == (r["case"] == "nula")
        assert (
            r["crossings"] == labels(r["recovery"]) and r["crossings"]["90.0"] == r["T"]
        )
        assert (
            r["sha"]
            == sha256((ROOT / "clips" / (r["key"] + ".mp4")).read_bytes()).hexdigest()
        )
    for i, case in enumerate(CASES):
        triple = rows[i * 3 : i * 3 + 3]
        assert tuple(r["crf"] for r in triple) == CRFS
        assert triple[0]["decodedRGB"] == triple[0]["feed"]
        for r in triple[1:]:
            assert r["decodedRGB"] is None
            assert all(
                triple[0][k] == r[k]
                for k in r
                if k not in {"sha", "crf", "decodedRGB", "key"}
            )
        assert triple[0]["case"] == case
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
    pairs, feeds, raw = set(), set(), set()
    for tag in tags:
        for seed in GROUPS[tag]:
            assert seed not in seeds
            seeds.add(seed)
            for r in validate(seed):
                assert r["key"] not in keys
                keys.add(r["key"])
                hashes.add(r["sha"])
                pairs.add(r["pair"])
                feeds.add(r["feed"])
                raw.add(r["raw"])
    assert len(feeds) == len(pairs) == len(raw) == 3 * len(seeds)
    for old in (
        (ROOT.parents[2] / "Research/Ciclos444/Evaluacion448.jsonl")
        .read_text()
        .splitlines()
    ):
        entry = json.loads(old)
        assert (
            entry["seed"] not in seeds
            and entry["key"] not in keys
            and entry["sha"] not in hashes
        )
    # Los dos bancos históricos completos, incluyendo ambas ampliaciones.
    for folder, first_run in (("ciclos456", 19), ("ciclos462", 23)):
        history = ROOT.parents[1] / folder / "banco" / "meta"
        for j, n in enumerate((8, 24, 24, 16)):
            first = 31000001 + (first_run + j) * 1000
            for seed in range(first, first + n):
                old_meta = json.loads((history / f"{seed}.json").read_text())
                assert len(old_meta) == 9
                for item in old_meta:
                    assert item["seed"] == seed and seed not in seeds
                    assert item["key"] not in keys and item["sha"] not in hashes
                    assert item["pair"] not in pairs
                    assert item["feed"] not in feeds and item["raw"] not in raw
    history = ROOT.parents[1] / "ciclos468" / "banco" / "meta"
    for first, n in (
        (31027019, 8),
        (31028033, 24),
        (31029001, 24),
        (31030001, 16),
        (31031001, 24),
    ):
        for seed in range(first, first + n):
            old_meta = json.loads((history / f"{seed}.json").read_text())
            assert len(old_meta) == 9
            for item in old_meta:
                assert item["seed"] == seed and seed not in seeds
                assert item["key"] not in keys and item["sha"] not in hashes
                assert item["pair"] not in pairs
                assert item["feed"] not in feeds and item["raw"] not in raw
    history = ROOT.parents[1] / "ciclos474" / "banco" / "meta"
    for first, n in ((31032001, 16), (31033001, 24), (31034001, 24), (31035001, 24)):
        for seed in range(first, first + n):
            old_meta = json.loads((history / f"{seed}.json").read_text())
            assert len(old_meta) == 9
            for item in old_meta:
                assert item["seed"] == seed and seed not in seeds
                assert item["key"] not in keys and item["sha"] not in hashes
                assert item["pair"] not in pairs
                assert item["feed"] not in feeds and item["raw"] not in raw
    history = ROOT.parents[1] / "ciclos480" / "banco" / "meta"
    for first, n in (
        (31036001, 16),
        (31037001, 32),
        (31038001, 32),
        (31039001, 32),
        (31040001, 32),
    ):
        for seed in range(first, first + n):
            old_meta = json.loads((history / f"{seed}.json").read_text())
            assert len(old_meta) == 9
            for item in old_meta:
                assert item["seed"] == seed and seed not in seeds
                assert item["key"] not in keys and item["sha"] not in hashes
                assert item["pair"] not in pairs
                assert item["feed"] not in feeds and item["raw"] not in raw
    history = ROOT.parents[1] / "ciclos486" / "banco" / "meta"
    for first, n in ((31041001, 16), (31042001, 32), (31043001, 32), (31044001, 32)):
        for seed in range(first, first + n):
            old_meta = json.loads((history / f"{seed}.json").read_text())
            assert len(old_meta) == 9
            for item in old_meta:
                assert item["seed"] == seed and seed not in seeds
                assert item["key"] not in keys and item["sha"] not in hashes
                assert item["pair"] not in pairs
                assert item["feed"] not in feeds and item["raw"] not in raw
    history = ROOT.parents[1] / "ciclos492" / "banco" / "meta"
    for first, n in ((31045001, 16), (31046001, 32), (31047001, 32), (31048001, 32)):
        for seed in range(first, first + n):
            old_meta = json.loads((history / f"{seed}.json").read_text())
            assert len(old_meta) == 9
            for item in old_meta:
                assert item["seed"] == seed and seed not in seeds
                assert item["key"] not in keys and item["sha"] not in hashes
                assert item["pair"] not in pairs
                assert item["feed"] not in feeds and item["raw"] not in raw
    history = ROOT.parents[1] / "ciclos498" / "banco" / "meta"
    for first, n in ((31049001, 8), (31050001, 24), (31051001, 24), (31052001, 16)):
        for seed in range(first, first + n):
            old_meta = json.loads((history / f"{seed}.json").read_text())
            assert len(old_meta) == 9
            for item in old_meta:
                assert item["seed"] == seed and seed not in seeds
                assert item["key"] not in keys and item["sha"] not in hashes
                assert item["pair"] not in pairs
                assert item["feed"] not in feeds and item["raw"] not in raw
    history = ROOT.parents[1] / "ciclos504" / "banco" / "meta"
    for first, n in ((31053001, 8), (31054001, 16), (31055001, 16), (31056001, 16)):
        for seed in range(first, first + n):
            old_meta = json.loads((history / f"{seed}.json").read_text())
            assert len(old_meta) == 9
            for item in old_meta:
                assert item["seed"] == seed and seed not in seeds
                assert item["key"] not in keys and item["sha"] not in hashes
                assert item["pair"] not in pairs
                assert item["feed"] not in feeds and item["raw"] not in raw
    for bank, first_run, sizes in (
        ("banco", 57, (8, 16, 16, 16)),
        ("replica514r", 61, (8, 8, 8)),
    ):
        history = ROOT.parents[1] / "ciclos510" / bank / "meta"
        for j, n in enumerate(sizes):
            first = 31000001 + (first_run + j) * 1000
            for seed in range(first, first + n):
                old_meta = json.loads((history / f"{seed}.json").read_text())
                assert len(old_meta) == 9 and seed not in seeds
                for item in old_meta:
                    assert item["seed"] == seed and item["key"] not in keys
                    assert item["sha"] not in hashes and item["pair"] not in pairs
                    assert item["feed"] not in feeds and item["raw"] not in raw
    text_seeds = set(map(str, seeds))
    for path in sorted(Path(__file__).resolve().parents[1].glob("Ciclos*/[EC]*.csv")):
        if path.parent.name == "Ciclos516" or not path.stem.startswith(
            ("Evaluacion", "Confirmacion")
        ):
            continue
        with path.open() as file:
            for old in csv.DictReader(file):
                assert old.get("seed", old.get("mano")) not in text_seeds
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
    # El emparejamiento de 367 no distinguía la codificación.
    # Solo se agrega la referencia al hermano después de la inferencia.
    lookup = {(r["seed"], r["crf"], r["case"]): i for i, r in enumerate(rows)}
    assert len(lookup) == len(rows)
    return [
        (i, lookup[r["seed"], r["crf"], "detenida"])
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
    with ProcessPoolExecutor(4, initializer=o.init) as pool:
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
    for folder in ("clips", "meta", "base", "fotos", "zonas"):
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
